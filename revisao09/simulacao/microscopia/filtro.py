"""Portos diferenciais de teste, com verificação independente por impedâncias."""

import numpy as np
from chave import PASTA, RESULTADOS, trocar

# L da malha em µH, C1 e C2 em nF, Rs e RL em ohm.
FILTROS = {
    "baixo": (5, 330, 100, 50, 50),
    "medio": (20, 330, 100, 50, 50),
    "alto": (80, 330, 100, 50, 50),
    "troca": (20, 100, 330, 50, 50),
    "assim": (20, 330, 100, 2, 500),
    "inverso": (20, 100, 330, 2, 500),
}


def filtro(nome):
    ldm, antes, depois, rs, rl = FILTROS[nome]
    return trocar(
        (PASTA / "filtro.cir").read_text(),
        ".param LDM=20u CANTES=330n CDEPOIS=100n RS=50 RL=50",
        f".param LDM={ldm}u CANTES={antes}n CDEPOIS={depois}n RS={rs} RL={rl}",
    )


def resposta(nome, f):
    ldm, antes, depois, rs, rl = FILTROS[nome]
    s = 2j * np.pi * f
    y1 = 1 / (0.08 + 1 / (s * antes * 1e-9)) + 1 / 2e6
    y2 = 1 / (0.08 + 1 / (s * depois * 1e-9)) + 1 / rl
    z = 0.24 + s * ldm * 1e-6
    h1 = 1 / (1 + rs * (y1 + 1 / (z + 1 / y2)))
    h2 = h1 / (1 + z * y2)
    return h1, h2


def insercao(nome, h):
    *_, rs, rl = FILTROS[nome]
    return 20 * np.log10((rl / (rs + rl)) / np.abs(h))


def analisar(ensaios):
    res = {}
    linhas = {"frequencia_Hz": np.logspace(1, 7, 901)}
    for nome, parametros in FILTROS.items():
        ac = ensaios[nome]
        f = ac["frequency"].real
        if len(f) != 901 or not np.allclose(f, linhas["frequencia_Hz"], rtol=1e-9, atol=0):
            raise ValueError(f"Grade AC incorreta em {nome}")
        h1, h2 = resposta(nome, f)
        erro = max(np.max(np.abs((x - y) / y)) for x, y in [(ac["ent"], h1), (ac["saida"], h2)])
        if erro > 1e-7:
            raise ValueError(f"Análise independente diverge no filtro {nome}, erro {erro:g}")
        db = insercao(nome, ac["saida"])
        linhas[nome + "_dB"] = db
        ldm, c1, c2, rs, rl = parametros
        frequencias = np.array([60, 65000, 150000, 250000, 1000000])
        res[nome] = {
            "L_uH": ldm,
            "C_antes_nF": c1,
            "C_depois_nF": c2,
            "Rs_ohm": rs,
            "RL_ohm": rl,
            "erro_relativo_maximo": float(erro),
            "perda_dB": dict(
                zip(map(str, frequencias), insercao(nome, resposta(nome, frequencias)[1]).tolist())
            ),
            "min_dB": float(db.min()),
            "freq_min_Hz": float(f[db.argmin()]),
        }
    np.savetxt(
        RESULTADOS / "filtro.csv",
        np.column_stack(list(linhas.values())),
        header=";".join(linhas),
        delimiter=";",
        comments="",
        fmt="%.11g",
    )
    for nome, ordem in {"iguais": ["medio", "troca"], "diferentes": ["assim", "inverso"]}.items():
        res[nome] = {
            "max_diferenca_dB": float(np.abs(linhas[ordem[0] + "_dB"] - linhas[ordem[1] + "_dB"]).max())
        }
    res["corrente_reativa_ideal_mA"] = {
        f"{v}V_{hz}Hz": 2 * np.pi * hz * (330 + 100) * 1e-9 * v * 1000 for v, hz in [(127, 60), (230, 50)]
    }
    return res
