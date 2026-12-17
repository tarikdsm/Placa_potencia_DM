"""Compara as hipóteses de realimentação e o elevador usando os modelos da TI."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from modelos import MODELOS, PASTA, RESULTADOS, TRABALHO, preparar

# Valores ilustrativos, por ordem R41 (inferior), R42 (superior) e Iref adicional em µA.
CC = {
    f"u7_{ri}_{ib}": (ri, rs, ib)
    for ri, rs in [(1370, 10700), (19100, 147000), (20000, 154000)]
    for ib in [0, 2, 4]
}
MALHA = {"pre": ("branco", 10700), "pos": ("v22", 10700), "preb": ("branco", 11060), "posb": ("v22", 11060)}
PU1 = {"lm_carga": 4.5e-3, "lm_rampa": 6.5e-3, "lm_h8": 4.5e-3}


def circuito(nome):
    if nome in CC:
        ri, rs, ib = CC[nome]
        texto = (PASTA / "divisor.cir").read_text()
        return texto.replace("RINF=1370 RSUP=10700 IB=2u", f"RINF={ri} RSUP={rs} IB={ib}u")
    if nome in MALHA:
        no, rs = MALHA[nome]
        texto = (PASTA / "optica.cir").read_text()
        for r in ("R42", "R39", "R46"):
            if texto.count(f"\n{r} branco ") != 1:
                raise ValueError(f"Rever ponto de amostragem de {r}")
            texto = texto.replace(f"\n{r} branco ", f"\n{r} {no} ")
        # Cada par difere só no ponto de amostragem. Com 11,06 kΩ o algoritmo
        # interrompeu o passo com a primeira tolerância. Os dois usam a segunda.
        if rs == 11060:
            texto = texto.replace(
                "reltol=.0006 abstol=3n vntol=4u itl4=260 chgtol=2e-14",
                "reltol=.001 abstol=5n vntol=5u itl4=300 chgtol=5e-14",
            )
        return texto.replace("RSUP=10700", f"RSUP={rs}")
    return (PASTA / (nome + ".cir")).read_text()


def conferir(nome):
    """O ngspice pode retornar 0 até para um transiente abortado. Confira os dados."""
    arq = TRABALHO / (nome + ".raw")
    texto = (TRABALHO / (nome + ".log")).read_text(errors="replace")
    contagem = re.search(r"No\. of Data Rows\s*:\s*(\d+)", texto)
    if not contagem or re.search(r"aborted|timestep too small|fatal|error:", texto, re.IGNORECASE):
        raise ValueError(f"{nome} interrompido ou incompleto. Verifique {nome}.log")
    with arq.open("rb") as f:
        cab = f.read(16384)
    inicial, sep, _ = cab.partition(b"Binary:\n")
    if not sep or b"Flags: real" not in inicial:
        raise ValueError(f"Formato RAW inválido em {nome}")
    linhas = inicial.decode().splitlines()
    header = dict(s.split(":", 1) for s in linhas if ":" in s and s[0] != "\t")
    n, m = int(header["No. Points"]), int(header["No. Variables"])
    col = [re.sub(r"^[iv]\((.+)\)$", r"\1", s.split()[1]) for s in linhas if s.startswith("\t")]
    offset = len(inicial) + len(sep)
    if m != len(set(col)) or n < 2 or n != int(contagem[1]) or arq.stat().st_size != offset + n * m * 8:
        raise ValueError(f"Truncamento ou contagens inconsistentes em {arq}")
    a = np.memmap(arq, "<f8", "r", offset=offset, shape=(n, m))
    if not np.isfinite(a).all() or not np.all(np.diff(a[:, 0]) > 0):
        raise ValueError(f"Sequência de dados inválida em {arq}")
    if nome in CC:
        if (
            col[0] != "v-sweep"
            or n != 12001
            or not np.allclose(a[:, 0], np.linspace(19, 25, n), rtol=0, atol=1e-8)
        ):
            raise ValueError(f"Varredura incompleta em {arq}")
    elif col[0] != "time" or not 0 <= a[0, 0] < 1e-7 or abs(a[-1, 0] - PU1.get(nome, 8e-3)) > 1e-10:
        raise ValueError(f"Intervalo incompleto em {arq}")
    return dict(zip(col, a.T))


def obter(nome, refazer, conferir_apenas):
    fonte = circuito(nome)
    inp = TRABALHO / (nome + ".cir")
    raw = inp.with_suffix(".raw")
    log = inp.with_suffix(".log")
    if (
        not refazer
        and inp.exists()
        and inp.read_text() == fonte
        and log.exists()
        and raw.exists()
        and min(log.stat().st_mtime_ns, raw.stat().st_mtime_ns) >= inp.stat().st_mtime_ns
    ):
        try:
            a = conferir(nome)
            print(nome, "· série completa", flush=True)
            return a
        except ValueError:
            if conferir_apenas:
                raise
    if conferir_apenas:
        raise ValueError(f"É preciso executar o caso {nome}")
    print("ngspice ·", nome, flush=True)
    inp.write_text(fonte)
    subprocess.run(
        ["ngspice", "-b", "-r", raw.name, "-o", log.name, inp.name],
        cwd=TRABALHO,
        stdout=subprocess.DEVNULL,
        check=True,
        timeout=5400,
    )
    return conferir(nome)


def cruzamentos(t, y, valor, subir=True):
    """Instantes interpolados nas duas amostras de cada transição."""
    positivo = y >= valor
    ix = np.flatnonzero((~positivo[:-1] & positivo[1:]) if subir else (positivo[:-1] & ~positivo[1:]))
    return t[ix] + (t[ix + 1] - t[ix]) * (valor - y[ix]) / (y[ix + 1] - y[ix])


def cc(nome, a):
    ri, rs, ib = CC[nome]
    v = a["reg"]
    (alvo,) = cruzamentos(v, a["vsensor"], 0.001)

    def amostra(col):
        return float(np.interp(alvo, v, a[col]))

    # O nó REF do modelo não carrega diretamente o divisor em corrente contínua.
    erro = v - a["ref"] * (1 + rs / ri) - ib * 1e-6 * rs
    if abs(erro).max() > 1e-3:
        raise ValueError(f"Corrente do nó REF inesperada em {nome}")
    return {
        "caso": nome,
        "R41_ohm": ri,
        "R42_ohm": rs,
        "Iref_adicional_uA": ib,
        "V_ideal": 2.495 * (1 + rs / ri) + ib * 1e-6 * rs,
        "V_LED_1mA": float(alvo),
        "V_REF": amostra("ref"),
        "V_K": amostra("k"),
        "I_K_mA": 1e3 * amostra("vsensork"),
        "V_opto": amostra("out"),
    }


def janela(a, chave, ini, fim):
    """Inclui as duas fronteiras e preserva todos os passos internos, mesmo os estreitos."""
    t = a["time"]
    i, j = t.searchsorted(ini, side="right"), t.searchsorted(fim)
    y = a[chave]
    limites = np.interp([ini, fim], t, y)
    return np.r_[ini, t[i:j], fim], np.r_[limites[0], y[i:j], limites[1]]


def media(t, y):
    return float(np.trapezoid(y, t) / (t[-1] - t[0]))


def medidas(a, chave, ini, fim):
    t, y = janela(a, chave, ini, fim)
    return {
        "media": media(t, y),
        "min": float(y.min()),
        "max": float(y.max()),
        "t_min_s": float(t[y.argmin()]),
        "t_max_s": float(t[y.argmax()]),
        "pp": float(np.ptp(y)),
    }


def optica(nome, a):
    no, rs = MALHA[nome]
    z = {
        k: medidas(a, k, 0.006, 0.008)
        for k in ["bruto", "out22", "out54", "ref7", "kat7", "vsensor", "ipk", "fbpri"]
    }
    return {
        "caso": nome,
        "no": no,
        "R42_ohm": rs,
        "R41_ohm": 1370,
        "V22_bruto": z["bruto"]["media"],
        "V22_conector": z["out22"]["media"],
        "V54_conector": z["out54"]["media"],
        "V22_bruto_pp": z["bruto"]["pp"],
        "V22_conector_pp": z["out22"]["pp"],
        "V_REF": z["ref7"]["media"],
        "V_REF_pp": z["ref7"]["pp"],
        "V_REF_max": z["ref7"]["max"],
        "V_K": z["kat7"]["media"],
        "I_LED_mA": 1e3 * z["vsensor"]["media"],
        "V_fb_primario": z["fbpri"]["media"],
        "comando_ipk_A": z["ipk"]["media"],
    }


def salvar(nome, linhas):
    with (RESULTADOS / nome).open("w", newline="") as f:
        tabela = csv.DictWriter(f, fieldnames=linhas[0], delimiter=";", lineterminator="\n")
        tabela.writeheader()
        tabela.writerows(linhas)


def comandos(a, ini, fim):
    """Conta períodos completos e os dois intervalos de condução a 2,2 V."""
    t, lo = janela(a, "gl", ini, fim)
    _, hi = janela(a, "gsu", ini, fim)
    subida = cruzamentos(t, lo, 2.2)
    descida = cruzamentos(t, lo, 2.2, subir=False)
    sobe_h = cruzamentos(t, hi, 2.2)
    desce_h = cruzamentos(t, hi, 2.2, subir=False)
    if len(subida) < 3:
        raise ValueError("Poucos pulsos para medir o período.")

    def internas(eventos):
        return eventos[(eventos > subida[0]) & (eventos < subida[-1])]

    down, up_h, dn_h = map(internas, (descida, sobe_h, desce_h))
    n = len(subida) - 1
    intervalo = subida[-1] - subida[0]
    resultado = {
        "ciclos_LO": n,
        "frequencia_Hz": float(n / intervalo),
        "ciclos_HO": len(up_h),
        "amostras_simultaneas": int(((lo >= 2.2) & (hi >= 2.2)).sum()),
    }
    if n == len(down) == len(up_h) == len(dn_h):
        resultado.update(
            fracao_LO=float(np.sum(down - subida[:-1]) / intervalo),
            LO_para_HO_min_ns=float(np.min(up_h - down) * 1e9),
            HO_para_LO_min_ns=float(np.min(subida[1:] - dn_h) * 1e9),
        )
    return resultado


def elevador(nome, a):
    fim = PU1[nome]
    ini = fim - 0.4e-3
    final = {
        k: medidas(a, k, ini, fim)
        for k in ("v54", "pout", "l2", "gl", "gsu", "gsd", "med", "fb", "comp", "ss", "vcc", "vin")
    }
    final["pin_W"] = -22 * final["vin"]["media"]
    t, v = janela(a, "v54", ini, fim)
    final["pcarga_W"] = media(t, v**2) / (108 if nome != "lm_rampa" else 180)
    d = {
        "intervalo_final_s": [ini, fim],
        "final": final,
        "portas": comandos(a, ini, fim),
        "tensao_V": medidas(a, "v54", float(a["time"][0]), fim),
        "corrente_A": medidas(a, "l2", float(a["time"][0]), fim),
        "shunt_V": medidas(a, "med", float(a["time"][0]), fim),
    }
    if nome != "lm_rampa":
        d["antes_V"] = medidas(a, "v54", 1e-3, 1.49e-3)
        d["degrau_V"] = medidas(a, "v54", 1.5e-3, fim)
    else:
        d["primeiro_cruzamento_54V_s"] = float(cruzamentos(a["time"], a["v54"], 54)[0])
    return d


def serie(nome, t, colunas):
    salvar_nome = RESULTADOS / (nome + ".csv")
    linhas = np.column_stack([t, *[np.interp(t, a["time"], a[k]) for a, k in colunas.values()]])
    np.savetxt(
        salvar_nome, linhas, delimiter=";", fmt="%.10g", comments="", header="tempo_s;" + ";".join(colunas)
    )


def comparar_chaves(dados, saidas):
    """Mesmas janelas para os dois degraus. Alinhar as portas pela borda de LO."""
    bordas = np.linspace(0.5e-3, 4.5e-3, 401)
    dt = np.linspace(-50, 220, 1351)
    saida = [(bordas[1:] + bordas[:-1]) * 0.5]
    chaves = [dt]
    rotulos = ["tempo_relativo_ns"]
    for nome, tag in (("lm_carga", "base"), ("lm_h8", "h8")):
        a = dados[nome]
        t = a["time"]
        v = a["v54"]
        # Integração exata da interpolação linear até cada borda interna.
        s = np.r_[0.0, np.cumsum(np.diff(t) * (v[1:] + v[:-1]) * 0.5)]
        ix = np.minimum(t.searchsorted(bordas), len(t) - 1)
        area = s[ix] - (t[ix] - bordas) * (v[ix] + np.interp(bordas, t, v)) * 0.5
        saida.append(np.diff(area) / np.diff(bordas))
        if abs(saidas[nome]["final"]["v54"]["media"] - np.mean(saida[-1][-40:])) > 1e-7:
            raise ValueError("Média final divergente em " + nome)
        ts = cruzamentos(t, a["gl"], 2.2, subir=False)
        ref = ts[ts <= t[-1] - dt[-1] * 1e-9][-1]
        saidas[nome]["portas"]["referencia_s"] = float(ref)
        for coluna in ["gl", "gsu", "sw"]:
            chaves.append(np.interp(ref + dt * 1e-9, t, a[coluna]))
            rotulos.append(tag + "_" + coluna + "_V")
    saida.append((saida[2] - saida[1]) * 1e3)
    for nome, colunas, header in [
        ("comparar_h8", saida, "t_centro_s;base_V;h8_V;diferenca_mV"),
        ("portas_h8", chaves, ";".join(rotulos)),
    ]:
        np.savetxt(
            RESULTADOS / (nome + ".csv"),
            np.column_stack(colunas),
            header=header,
            delimiter=";",
            comments="",
            fmt="%.10g",
        )


def resumir(dados):
    dc = [cc(n, dados[n]) for n in CC]
    pares = [optica(n, dados[n]) for n in MALHA]
    saidas = {n: elevador(n, dados[n]) for n in PU1}
    comparar_chaves(dados, saidas)
    salvar("divisores.csv", dc)
    salvar("comparacao.csv", pares)
    # Para os gráficos de tendências, calcular a média de cada período do flyback
    # por integração nos passos do RAW em vez de subamostrar uma ondulação rápida.
    contornos = np.arange(1, 521) / 65000
    linhas = {"t_centro_s": (contornos[:-1] + contornos[1:]) / 2}
    for nome in MALHA:
        a = dados[nome]
        t, y = a["time"], a["out22"]
        integral = np.r_[0.0, np.cumsum(np.diff(t) * (y[:-1] + y[1:]) * 0.5)]
        k = np.minimum(t.searchsorted(contornos), len(t) - 1)
        dy = np.interp(contornos, t, y)
        area = integral[k] - (t[k] - contornos) * 0.5 * (y[k] + dy)
        linhas[nome + "_V"] = np.diff(area) / np.diff(contornos)
    np.savetxt(
        RESULTADOS / "ciclos.csv",
        np.column_stack(list(linhas.values())),
        delimiter=";",
        fmt="%.10g",
        header=";".join(linhas),
        comments="",
    )
    for nome in PU1:
        a = dados[nome]
        amostras = np.unique(
            np.r_[
                np.linspace(a["time"][0], PU1[nome], 2501),
                a["time"][a["v54"].argmin()],
                a["time"][a["v54"].argmax()],
            ]
        )
        serie(nome, amostras, {k + "_V": (a, k) for k in ("v54", "ss", "fb", "comp")})
    a = dados["lm_carga"]
    serie(
        "portas",
        np.linspace(4.48e-3, 4.492e-3, 3001),
        {"LO_V": (a, "gl"), "HO_menos_SW_V": (a, "gsu"), "XL2_A": (a, "l2"), "shunt_V": (a, "med")},
    )
    serie(
        "referencia",
        np.linspace(7.92e-3, 8e-3, 2501),
        {n + "_" + k + "_V": (dados[n], k) for n in ("pre", "pos") for k in ("ref7", "out22", "bruto")},
    )
    resumo = {
        "modelos_sha256": {n: m[-1] for n, m in MODELOS.items()},
        "casos": {
            n: {
                "pontos": len(next(iter(a.values()))),
                "circuito_sha256": hashlib.sha256(circuito(n).encode()).hexdigest(),
            }
            for n, a in dados.items()
        },
        "divisores": dc,
        "optica": pares,
        **saidas,
    }
    (RESULTADOS / "resumo.json").write_text(json.dumps(resumo, indent=2, allow_nan=False) + "\n")
    for p in pares:
        print(p["caso"], "· saída", round(p["V22_conector"], 4), "V")
    for n, d in saidas.items():
        print(
            n,
            "· saída",
            round(d["final"]["v54"]["media"], 4),
            "V ·",
            round(d["portas"]["frequencia_Hz"] / 1e3, 3),
            "kHz",
        )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--instalar", action="store_true", help="Obtém as bibliotecas da TI se faltarem.")
    cli.add_argument("--pacote", action="store_true", help="Gera o ZIP com os resultados e os dados brutos.")
    acao = cli.add_mutually_exclusive_group()
    acao.add_argument(
        "--conferir", action="store_true", help="Exige séries locais completas sem simular de novo."
    )
    acao.add_argument("--refazer", action="store_true", help="Repete todas as simulações.")
    args = cli.parse_args()
    preparar(args.instalar)
    nomes = [*PU1, *MALHA, *CC]
    with ThreadPoolExecutor(max_workers=4) as pool:
        tarefas = {n: pool.submit(obter, n, args.refazer, args.conferir) for n in nomes}
        dados = {n: t.result() for n, t in tarefas.items()}
    resumir(dados)
    from figuras import gerar

    gerar()
    if args.pacote:
        from distribuir import pacote

        pacote(nomes)


if __name__ == "__main__":
    main()
