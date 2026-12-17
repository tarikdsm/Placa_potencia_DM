"""Sensibilidade de D6, D11 e do fio preto à troca do modelo de XQ1."""

import argparse
import csv
import hashlib
import itertools
import json
import sys

import numpy as np
from bancos import (
    ANALOGO,
    ATRASO_PS,
    CASOS,
    DEFASADOS,
    PASSOS,
    PASTA,
    RESISTIVOS,
    RESULTADOS,
    SL10,
    SPICE,
    SUAVE,
    TOL,
    TRABALHO,
)
from retificadores import conferir
from simular import casos

PERIODO = 1 / 65000
CICLOS = 130


def cruzamentos(t, y, nivel, subir=True):
    acima = y >= nivel
    ix = np.flatnonzero((~acima[:-1] & acima[1:]) if subir else (acima[:-1] & ~acima[1:]))
    return t[ix] + np.diff(t)[ix] * (nivel - y[ix]) / (y[ix + 1] - y[ix])


def medir_teste(nome, a):
    t, g, v = a["time"], a["drv"], a["dsx"]
    (on,) = cruzamentos(t, g, 1)
    (off,) = cruzamentos(t, g, 9, False)
    (t90,) = cruzamentos(t, v, 315, False)
    (t10,) = cruzamentos(t, v, 35, False)
    (r10,) = cruzamentos(t, v, 35)
    (r90,) = cruzamentos(t, v, 315)
    if not (on < t90 < t10 < off < r10 < r90):
        raise ValueError(f"Sequência de chaveamento inesperada em {nome}")
    lo, hi = 100e-9, 690e-9
    x = np.r_[lo, t[(t > lo) & (t < hi)], hi]
    return {
        "Rg_ohm": RESISTIVOS[nome],
        "td_on_ns": float(t90 - on) * 1e9,
        "tr_ns": float(t10 - t90) * 1e9,
        "td_off_ns": float(r10 - off) * 1e9,
        "tf_ns": float(r90 - r10) * 1e9,
        "Vds_ligado_V": float(np.interp(6e-7, t, v)),
        "Q_entrada_nC": float(np.trapezoid(-np.interp(x, t, a["vdrv"]), x)) * 1e9,
    }


def medir(nome, a, ciclos=None):
    vac, cp, xq, br = CASOS[nome]
    passo = PASSOS.get(nome, 40)
    t, v = a["time"], a["ret-sw"]
    corrente = a.get("vdx", np.zeros_like(v))
    if br:
        rd = (146 - br) / (4.1 - 0.001)
        ic = np.sign(v) * np.maximum(0, (np.abs(v) - br) / rd + 0.001)
        if not np.allclose(corrente, ic, rtol=1e-5, atol=1e-7):
            raise ValueError(f"Corrente do ramo de D11 divergente em {nome}")

    def media(x):
        return float(np.trapezoid(x, t) / (t[-1] - t[0]))

    # As fronteiras são do relógio do primário. Não alinhar duas curvas pelo pico.
    bordas = 0.006 + np.arange(CICLOS + 1) * PERIODO
    idx = t.searchsorted(bordas)
    idx[0], idx[-1] = 0, len(t)
    if (
        np.min(np.diff(idx)) < 100
        or np.max(np.diff(t)) > (passo + 0.01) * 1e-9
        or np.min([np.max(a["gate"][i:j]) for i, j in itertools.pairwise(idx)]) < 0.9
    ):
        raise ValueError("Ciclo de T1 ausente ou passo incorreto em " + nome)
    picos = np.maximum.reduceat(v, idx[:-1])
    if ciclos is not None:
        for c, (i, j) in enumerate(itertools.pairwise(idx)):
            k = i + int(np.argmax(v[i:j]))
            if v[k] != picos[c]:
                raise ValueError("Inconsistência no pico de " + nome)
            ciclos.writerow(
                [
                    nome,
                    c + 1,
                    j - i,
                    t[k] * 1e3,
                    (t[k] - bordas[c]) * 1e9,
                    v[k],
                    int(picos[c] > 100),
                    float(corrente[i:j].max()),
                ]
            )
    k = v.argmax()
    ciclo = idx.searchsorted(k, side="right") - 1
    tref = bordas[ciclo]
    ini, fim = idx[ciclo : ciclo + 2]

    # Largura de cada excursão que ultrapassa o ponto de referência.
    def largura(x, n, chave):
        subida = cruzamentos(t, x, n)
        descida = cruzamentos(t, x, n, False)
        if len(subida) != len(descida) or not np.all(descida > subida):
            raise ValueError(f"Pulso aberto em {nome}, {chave}")
        return {
            chave + "_eventos": len(subida),
            chave + "_duracao_max_ns": float(np.max(descida - subida, initial=0)) * 1e9,
        }

    r = dict(
        caso=nome,
        Vca=vac,
        Cp_pF=cp,
        XQ1=xq,
        Ron_ohm=(
            ""
            if xq.startswith("rg")
            else (0.32 if nome == "ac230" or (xq == "filme" and nome != "ar230") else 0.52)
        ),
        D6="Dsl" if nome in SL10 else "analogo" if nome in ANALOGO else "Dret",
        passo_max_ns=passo,
        reltol=float(TOL[nome]),
        deslocamento_elevador_ps=ATRASO_PS[nome],
        deslocamento_rampa_ps=100 if nome in DEFASADOS else 0,
        deslocamento_inicio_ps=250 if nome in DEFASADOS else 0,
        comparador="suave" if nome in SUAVE else "ideal",
        D11_a_1mA_V=br,
        V_inversa_max=float(v[k]),
        V_inversa_mediana_picos=float(np.median(picos)),
        V_inversa_min_picos=float(picos.min()),
        V_min=float(v.min()),
        t_pico_ms=float(t[k]) * 1e3,
        ciclo=int(ciclo + 1),
        t_apos_relogio_ns=float(t[k] - tref) * 1e9,
        ciclos_acima_100V=int((picos > 100).sum()),
        **largura(v, 100, "acima_100V"),
        I_D11_max_A=float(corrente.max()),
        P_D11_mW=1e3 * media(v * corrente),
        **largura(corrente, 1e-3, "D11_acima_1mA"),
        V22_medio=media(a["out22"]),
        V54_medio=media(a["out54"]),
    )
    if "dsx" in a:
        r.update(Vds_max_V=float(a["dsx"].max()), Vgs_max_V=float(a["gsx"].max()))
    if not 1 < r["t_apos_relogio_ns"] < 200:
        raise ValueError(f"O pico não está na janela de fechamento em {nome}")
    y = {
        "tempo_ns": (t[ini:fim] - tref) * 1e9,
        "inversa_V": v[ini:fim],
        "D11_A": corrente[ini:fim],
        "secundario_A": a["vsec"][ini:fim],
    }
    if "dsx" in a:
        for col in ["gsx", "dsx"]:
            y[col + "_V"] = a[col][ini:fim]
    return r, y


def gravar(nome, dados):
    np.savetxt(
        RESULTADOS / (nome + ".csv"),
        np.column_stack(list(dados.values())),
        header=";".join(dados),
        delimiter=";",
        comments="",
        fmt="%.17g",
    )


def sobrepor(nome, origem, escolha):
    """União dos tempos de integração. Inclui todos os máximos sem extrapolar."""
    series = [origem[n]["tempo_ns"] for n, k in escolha]
    t0 = max(1.0, max(t[0] for t in series))
    t1 = 220.0
    t = np.unique(np.concatenate([[t0, t1]] + [x[(x > t0) & (x < t1)] for x in series]))
    saida = {"tempo_ns": t}
    for n, k in escolha:
        curva = origem[n]
        y = np.interp(t, curva["tempo_ns"], curva[k])
        if k == "inversa_V" and y.max() != curva[k].max():
            raise ValueError(f"Pico perdido ao amostrar {n}")
        saida[n + "_" + k] = y
    gravar(nome, saida)


def resultados(dados):
    fontes = {
        n: {
            "pontos": len(a["time"]),
            "coincidencias_RAW": int(np.count_nonzero(np.diff(a["time"]) == 0)),
            "circuito_sha256": hashlib.sha256((TRABALHO / (n + ".cir")).read_bytes()).hexdigest(),
        }
        for n, a in dados.items()
    }
    switches = {n: medir_teste(n, dados[n]) for n in RESISTIVOS}
    medidas, curvas = {}, {}
    with (RESULTADOS / "ciclos.csv").open("w", newline="") as f:
        ciclos = csv.writer(f, delimiter=";", lineterminator="\n")
        ciclos.writerow(
            [
                "caso",
                "ciclo",
                "amostras",
                "t_pico_ms",
                "t_apos_relogio_ns",
                "V_inversa_max",
                "acima_100V",
                "I_D11_max_A",
            ]
        )
        for n in CASOS:
            medidas[n], curvas[n] = medir(n, dados[n], ciclos)
            print(n, round(medidas[n]["V_inversa_max"], 3), "V", round(medidas[n]["P_D11_mW"], 4), "mW")
    with (RESULTADOS / "picos.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=medidas["ah230"].keys(), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(medidas.values())
    for arquivo, lista in [
        ("modelos", ["a230", "aq230", "ag230", "ah230"]),
        ("precisao", ["a230", "a10", "aq230", "aqf230", "aq10", "aq5"]),
        ("supressor", ["a230", "b230", "c230", "a127"]),
        ("comparar_sl", ["a230", "as230", "aq230", "asq230", "ah230", "ash230", "bs230", "bsh230"]),
        ("supressor_fino", ["aq5", "bq5", "cq5"]),
        ("retificadores", ["a230", "at230", "aq230", "atq230", "ah230", "ath230"]),
    ]:
        selecao = [(n, "inversa_V") for n in lista]
        if arquivo == "supressor":
            selecao += [("b230", "D11_A"), ("c230", "D11_A")]
        if arquivo == "supressor_fino":
            selecao += [("bq5", "D11_A"), ("cq5", "D11_A")]
        sobrepor(arquivo, curvas, selecao)
    sobrepor("chaves", curvas, [(n, k) for n in ["ag230", "ah230"] for k in ["gsx_V", "dsx_V", "inversa_V"]])
    ajuste = {}
    for ref, fino in [("a230", "af230"), ("aq230", "aqf230"), ("ahs230", "ahf230")]:
        ajuste[ref] = medidas[fino]["V_inversa_max"] - medidas[ref]["V_inversa_max"]
    relatorio = {
        "ajuste_D6": conferir(),
        "casos": fontes,
        "resistivo": switches,
        "retorno": medidas,
        "diferenca_passo_V": ajuste,
    }
    (RESULTADOS / "resumo.json").write_text(json.dumps(relatorio, indent=2, allow_nan=False) + "\n")
    return relatorio


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    grupo = cli.add_mutually_exclusive_group()
    grupo.add_argument("--conferir", action="store_true", help="Confere os arquivos locais sem simular.")
    grupo.add_argument("--refazer", action="store_true", help="Executa todos os ensaios de novo.")
    cli.add_argument(
        "--pacote", action="store_true", help="Distribui relatórios, entradas e séries completas em ZIP."
    )
    args = cli.parse_args()
    dados = casos("conferir" if args.conferir else ("refazer" if args.refazer else "obter"))
    r = resultados(dados)
    from graficos import gerar

    gerar(r)
    if args.pacote:
        sys.path.append(str(SPICE))
        from arquivos_spice import compactar

        compactar(
            "Retorno_UDR",
            PASTA,
            TRABALHO,
            list(dados),
            [
                "picos.csv",
                "ciclos.csv",
                "comparar_sl.csv",
                "supressor_fino.csv",
                "precisao.csv",
                "precisao.png",
                "diodos.png",
                "modelos.csv",
                "supressor.csv",
                "retificadores.csv",
                "chaves.csv",
                "resumo.json",
                "retorno.png",
                "comutacao.png",
            ],
        )


if __name__ == "__main__":
    main()
