"""Ensaios ligados às micrografias M11 a M14. Gere os bancos e confira os RAW do ngspice."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from chave import (
    BASE,
    CASOS,
    PASTA,
    PF,
    RAIZ,
    RESULTADOS,
    TRABALHO,
    VOLTS,
    carga_energia,
    entrada,
)
from filtro import FILTROS, analisar, filtro


def ler(nome):
    """Mesmo com código de saída zero, o ngspice pode deixar um RAW incompleto."""
    raw = TRABALHO / (nome + ".raw")
    log = raw.with_suffix(".log").read_text(errors="replace")
    rows = re.search(r"No\. of Data Rows\s*:\s*(\d+)", log)
    if not rows or re.search(r"aborted|timestep too small|fatal|error:|warning:", log, re.IGNORECASE):
        raise ValueError(f"Rever avisos, falha ou interrupção em {nome}.log")
    with raw.open("rb") as arq:
        cab, sep, _ = arq.read(16384).partition(b"Binary:\n")
    if not sep:
        raise ValueError(f"RAW sem dados binários em {nome}")
    linhas = cab.decode().splitlines()
    attrs = dict(l.split(":", 1) for l in linhas if ":" in l and not l.startswith("\t"))
    m, n = int(attrs["No. Variables"]), int(attrs["No. Points"])
    col = [re.sub(r"^[iv]\((.+)\)$", r"\1", l.split()[1]) for l in linhas if l.startswith("\t")]
    freq = nome in FILTROS
    esperado = (
        ["frequency", "ent", "saida"]
        if freq
        else (
            ["time", "dreno", "fonte", "vteste", "q"]
            if nome == "rampa"
            else ["time", "bus", "dreno", "fonte", "gate", "gram", "out22", "out54", "ldisp"]
        )
    )
    tipo = np.dtype("<c16" if freq else "<f8")
    if (
        n != int(rows[1])
        or n < 2
        or set(col) != set(esperado)
        or m != len(esperado)
        or len(col) != m
        or col[0] != esperado[0]
        or attrs["Flags"].strip() != ("complex" if freq else "real")
        or raw.stat().st_size != len(cab + sep) + n * m * tipo.itemsize
    ):
        raise ValueError(f"Colunas, amostras ou tamanho de {nome} divergentes")
    a = np.memmap(raw, tipo, "r", offset=len(cab + sep), shape=(n, m))
    t = a[:, 0].real
    dt = np.diff(t)
    # No flanco de um gerador PULSE podem ocorrer passos internos menores que
    # a resolução de um double no tempo absoluto do ensaio. Mantemos o RAW
    # intacto, verificamos o desvio e integramos esses trechos com duração zero.
    repetidos = np.flatnonzero(dt == 0)
    if len(repetidos) and (
        nome not in CASOS or len(repetidos) > 32 or np.max(np.abs(a[repetidos + 1] - a[repetidos])) > 0.001
    ):
        raise ValueError(f"Amostras simultâneas incompatíveis em {nome}")
    if np.any(dt < 0) or not np.isfinite(a).all():
        raise ValueError(f"Sequência inválida em {nome}")
    if not freq:
        fim = 1.4e-6 if nome == "rampa" else 0.008
        if not (0 <= t[0] < 1e-7 and abs(t[-1] - fim) < 1e-12):
            raise ValueError(f"Janela interrompida em {nome}")
    return dict(zip(col, a.T))


def simular(nome, refazer, conferir):
    texto = filtro(nome) if nome in FILTROS else entrada(nome)
    cir = TRABALHO / (nome + ".cir")
    arquivos = [cir.with_suffix(ext) for ext in (".log", ".raw")]
    if (
        not refazer
        and cir.is_file()
        and cir.read_text() == texto
        and all(p.is_file() and p.stat().st_mtime_ns >= cir.stat().st_mtime_ns for p in arquivos)
    ):
        try:
            return ler(nome)
        except ValueError:
            if conferir:
                raise
    if conferir:
        raise ValueError(f"Falta repetir o caso {nome}")
    print(f"Executando {nome}", flush=True)
    cir.write_text(texto)
    log, raw = arquivos
    subprocess.run(
        ["ngspice", "-b", "-r", raw.name, "-o", log.name, cir.name],
        cwd=TRABALHO,
        check=True,
        stdout=subprocess.DEVNULL,
        timeout=1800,
    )
    return ler(nome)


def tabela_coss(a):
    """Compara o modelo SPICE de carga com quadratura independente no eixo de Vds."""
    t = a["time"]
    v = a["dreno"] - a["fonte"]
    i = -a["vteste"]
    topo = int(v.argmax())
    dados = []
    for volt in VOLTS:
        q, e = carga_energia(volt)
        # Incerteza de leitura da figura: as retas na escala logarítmica
        # e na escala linear entre dois pontos não dão a mesma integral.
        eixo = np.linspace(0, volt, max(2, int(volt) * 100 + 1))
        curva_log = np.exp(np.interp(eixo, VOLTS, np.log(PF)))
        dados.append(
            (
                volt,
                np.interp(volt, VOLTS, PF),
                q,
                e,
                1e3 * q / volt if volt else PF[0],
                2e6 * e / volt**2 if volt else PF[0],
                1e-3 * np.trapezoid(curva_log, eixo),
                1e-6 * np.trapezoid(curva_log * eixo, eixo),
            )
        )
    np.savetxt(
        RESULTADOS / "capacitancia.csv",
        np.array(dados),
        delimiter=";",
        fmt="%.10g",
        comments="",
        header="Vds_V;Coss_pF;Q_nC;E_uJ;C_carga_pF;C_energia_pF;Q_log_nC;E_log_uJ",
    )
    # Em 700 V a fonte inverte o sentido. Separamos os dois trechos no vértice.
    q, e = carga_energia(700)
    erro_q = max(abs(np.interp(VOLTS, v[: topo + 1], a["q"][: topo + 1]) - np.array(dados)[:, 2]))
    if abs(v[topo] - 700) > 1e-7 or erro_q > 1e-4 or abs(a["q"][-1]) > 1e-7:
        raise ValueError("A carga do modelo diverge da integral de Coss")
    r = {"erro_max_nC_nos_vertices": float(erro_q), "Q700_nC": float(q), "E700_uJ": float(e)}
    for nome, trecho in [("subida", slice(None, topo + 1)), ("descida", slice(topo, None))]:
        dq = abs(np.trapezoid(i[trecho], t[trecho])) * 1e9
        de = abs(np.trapezoid(i[trecho] * v[trecho], t[trecho])) * 1e6
        if abs(dq / q - 1) > 2e-4 or abs(de / e - 1) > 2e-4:
            raise ValueError(f"Rever a integral de corrente na {nome}")
        r[nome] = {"Q_nC": float(dq), "E_uJ": float(de)}
    return r


def corte(nome, a):
    """Janela de 6 a 8 ms, conservando os picos estreitos e o marco exato de desligamento."""
    t = a["time"]
    janela = np.flatnonzero(t >= 0.006)
    p = janela[a["dreno"][janela].argmax()]
    ds = a["dreno"] - a["fonte"]
    pds = janela[ds[janela].argmax()]
    gate = a["gate"]
    i = np.flatnonzero((gate[1 : p + 1] <= 0.5) & (gate[:p] > 0.5))[-1]
    t0 = t[i] + (t[i + 1] - t[i]) * (gate[i] - 0.5) / (gate[i] - gate[i + 1])
    mask = (t >= t0 - 0.60e-6) & (t <= t0 + 2.30e-6)
    if np.any(np.diff(t[mask]) <= 0):
        raise ValueError(f"Verificar os instantes na janela ampliada de {nome}")
    if not mask[p] or t[p] - t0 > 1e-6:
        raise ValueError(f"Pico sem origem clara em {nome}")
    linhas = np.column_stack(
        [
            t[mask],
            1e6 * (t[mask] - t0),
            gate[mask],
            a["dreno"][mask],
            ds[mask],
            a["gram"][mask],
            a["ldisp"][mask],
        ]
    )
    np.savetxt(
        RESULTADOS / ("pico_" + nome + ".csv"),
        linhas,
        delimiter=";",
        fmt="%.12g",
        comments="",
        header="tempo_s;apos_abertura_us;gate;dreno;Vds_V;grampo_V;Iprim_A",
    )

    def media(v):
        k = t.searchsorted(0.006, side="right")
        return float(np.trapezoid(np.r_[np.interp(0.006, t, v), v[k:]], np.r_[0.006, t[k:]]) / 0.002)

    return {
        "Vca": CASOS[nome][0],
        "coincidencias_tempo_RAW": int((np.diff(t) == 0).sum()),
        "passo_maximo_ns": CASOS[nome][-1],
        "dispersao_uH": CASOS[nome][1],
        "C2_nF": {"c2_baixa": 1, "c2_alta": 4.7}.get(nome, 2.2),
        "extrapolou_curva": bool(ds[pds] > 700),
        "pico_dreno_V": float(a["dreno"][p]),
        "Vds_max_V": float(ds[pds]),
        "pico_s": float(t[p]),
        "apos_abertura_ns": float((t[p] - t0) * 1e9),
        "barramento_no_pico_V": float(a["bus"][p]),
        "saida22_V": media(a["out22"]),
        "saida54_V": media(a["out54"]),
        "dissipacao_R37_R38_W": media(a["gram"] ** 2 / 130500),
        "Vds_min_V": float(ds[janela].min()),
    }


def resumo(d):
    base = json.loads((BASE / "resultados/resumo.json").read_text())
    med = {n: corte(n, d[n]) for n in CASOS}
    res = {
        "chave": med,
        "filtro": analisar(d),
        "integral": tabela_coss(d["rampa"]),
        "pontos": {n: len(next(iter(a.values()))) for n, a in d.items()},
        "circuitos_sha256": {
            n: hashlib.sha256((TRABALHO / (n + ".cir")).read_bytes()).hexdigest() for n in d
        },
    }
    for chave, caso in [("carga", "nominal"), ("alta", "rede230"), ("dispersao", "limite")]:
        anterior = base["chaveamento"][caso]["dreno"]["max"]
        med[chave]["pico_anterior_V"] = anterior
        med[chave]["delta_V"] = med[chave]["pico_dreno_V"] - anterior
    (RESULTADOS / "resumo.json").write_text(json.dumps(res, indent=2, allow_nan=False) + "\n")
    for n, j in med.items():
        print(f"{n:12} dreno {j['pico_dreno_V']:7.3f} V · Vds {j['Vds_max_V']:7.3f} V")
    return res


def pacote(nomes):
    saida = RAIZ / "resultados"
    saida.mkdir(exist_ok=True)
    dest = saida / "Microscopia_UDR.zip"
    base = "Microscopia_UDR/"
    arqs = {"README.md": PASTA / "README.md"}
    for n in nomes:
        for ext in [".cir", ".raw", ".log"]:
            arqs["ensaios/" + n + ext] = TRABALHO / (n + ext)
    for p in sorted(RESULTADOS.iterdir()):
        if p.suffix in {".csv", ".png", ".json"}:
            arqs["resultados/" + p.name] = p

    def sha(p):
        with p.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    hashes = {s: sha(p) for s, p in arqs.items()}
    with tempfile.TemporaryDirectory(dir=saida) as pasta:
        out = Path(pasta) / dest.name
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            for s, p in arqs.items():
                z.write(p, base + s)
            z.writestr(base + "SHA256SUMS.txt", "".join(f"{h}  {s}\n" for s, h in hashes.items()))
        with zipfile.ZipFile(out) as z:
            for s, h in hashes.items():
                with z.open(base + s) as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != h:
                        raise ValueError(f"Resultado divergente em {s}")
        out.replace(dest)
    print(f"{dest} · {len(arqs)} arquivos validados")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--refazer", action="store_true", help="Executa novamente os 19 ensaios.")
    g.add_argument(
        "--conferir", action="store_true", help="Verifica os dados locais sem repetir a simulação."
    )
    p.add_argument(
        "--pacote", action="store_true", help="Monta um pacote com circuitos e resultados completos."
    )
    args = p.parse_args()
    TRABALHO.mkdir(parents=True, exist_ok=True)
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    nomes = ["rampa", *FILTROS, *CASOS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        tarefas = {n: pool.submit(simular, n, args.refazer, args.conferir) for n in nomes}
        dados = {n: t.result() for n, t in tarefas.items()}
    r = resumo(dados)
    from figuras import gerar

    gerar(r)
    if args.pacote:
        pacote(nomes)


if __name__ == "__main__":
    main()
