"""Gráficos para comparar hipóteses no tempo e no ponto de polarização."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from modelos import PASTA, RESULTADOS

TINTA, GRIS = "#143146", "#496376"
MAR, AZUL, COBRE, UVA = "#007971", "#2e55b0", "#b34b1e", "#814496"
NUM = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
plt.rcParams.update(
    {
        "font.size": 10.5,
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.bottom": False,
        "axes.spines.left": False,
        "axes.spines.right": False,
    }
)


def abrir(nome, base=RESULTADOS):
    return np.genfromtxt(base / (nome + ".csv"), delimiter=";", names=True)


def plano(titulo, linha):
    fig, grade = plt.subplots(2, 2, figsize=(13.7, 8.55))
    fig.subplots_adjust(left=0.071, bottom=0.133, top=0.786, right=0.958, wspace=0.24, hspace=0.54)
    fig.text(0.071, 0.925, titulo, fontsize=23, color=TINTA, weight="bold")
    fig.text(0.071, 0.879, linha, color=GRIS, fontsize=12)
    fig.text(
        0.071,
        0.039,
        "UDR   /   REVISÃO 09    •    SIMULAÇÕES EM NGSPICE    •    COMPONENTES DE ENSAIO",
        color=GRIS,
        fontsize=9,
        weight="bold",
    )
    fig.text(0.955, 0.039, "Sem validação física", color=COBRE, fontsize=10, ha="right")
    for ax in grade.flat:
        ax.tick_params(colors=GRIS, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.65, color="#d1e0e7")
        ax.xaxis.set_major_formatter(NUM)
        ax.yaxis.set_major_formatter(NUM)
    return fig, grade.flat


def cab(ax, titulo, eixo="Tempo (ms)"):
    ax.set_title(titulo, loc="left", fontsize=13.5, weight="bold", color=TINTA, pad=15)
    ax.set_xlabel(eixo, color=GRIS, labelpad=5)


def legenda(ax, local="best", cols=1):
    ax.legend(
        loc=local,
        ncols=cols,
        fontsize=9.6,
        labelcolor=TINTA,
        handlelength=2.2,
        borderaxespad=0.2,
        framealpha=0.92,
        facecolor="white",
        edgecolor="white",
    )


def exportar(fig, nome):
    fig.savefig(RESULTADOS / (nome + ".png"), dpi=148, facecolor="white")
    plt.close(fig)


def gerar():
    r = json.loads((RESULTADOS / "resumo.json").read_text())
    fig, (a, b, c, d) = plano(
        "Qual ponto fornece a amostra de 22 V?",
        "U7 com modelo TL431 da TI   •   Optoacoplador com ganho unitário   •   Mesmos dois pontos, dois divisores",
    )
    cab(a, "Tensão de teste para 1 mA no LED (V)", "Corrente adicional em REF (µA)")
    for ri, co, marca in [(1370, AZUL, "o"), (19100, MAR, "s"), (20000, COBRE, "^")]:
        casos = [s for s in r["divisores"] if s["R41_ohm"] == ri]
        label = f"{ri / 1000:g} e {casos[0]['R42_ohm'] / 1000:g} kΩ".replace(".", ",")
        a.plot(
            [s["Iref_adicional_uA"] for s in casos],
            [s["V_LED_1mA"] for s in casos],
            color=co,
            marker=marca,
            lw=2,
            ms=7,
            label=label,
        )
    a.set_xticks([0, 1, 2, 3, 4])
    a.set_ylim(21.61, 22.40)
    legenda(a, "upper left")
    cab(b, "Saída de 22 V por ciclo (V)")
    ciclos = abrir("ciclos")
    b.axvline(1.5, color=GRIS, lw=1, ls="--")
    for n, co, ls, tag in [
        ("pre", COBRE, "-", "Antes · 10,70 kΩ"),
        ("pos", MAR, "-", "Depois · 10,70 kΩ"),
        ("preb", UVA, "--", "Antes · 11,06 kΩ"),
        ("posb", AZUL, "--", "Depois · 11,06 kΩ"),
    ]:
        b.plot(ciclos["t_centro_s"] * 1e3, ciclos[n + "_V"], color=co, lw=1.8, ls=ls, label=tag)
    b.set(xlim=(0, 8), ylim=(20.96, 23.38))
    legenda(b, "upper right", 2)
    rr = abrir("referencia")
    x = 1e6 * (rr["tempo_s"] - rr["tempo_s"][0])
    cab(c, "Antes e depois de L7, no caso «pre» (V)", "Tempo a partir de 7,92 ms (µs)")
    c.plot(x, rr["pre_bruto_V"], color=COBRE, label="Antes de L7", lw=1.8)
    c.plot(x, rr["pre_out22_V"], color=MAR, label="Conector", lw=2)
    c.set(xlim=(0, 80), ylim=(21.05, 22.08))
    legenda(c, "upper right", 2)
    cab(d, "Tensão em REF nos dois casos de 10,70 kΩ (V)", "Tempo a partir de 7,92 ms (µs)")
    d.plot(x, rr["pre_ref7_V"], color=COBRE, label="Amostra antes de L7", lw=1.8)
    d.plot(x, rr["pos_ref7_V"], color=MAR, ls="--", label="Amostra depois", lw=2)
    d.set(xlim=(0, 80), ylim=(2.19, 2.66))
    legenda(d, "upper right", 2)
    exportar(fig, "optica")

    fig, (a, b, c, d) = plano(
        "Quanto tempo o elevador leva para reagir?",
        "LM5121 da TI   •   Entrada ideal de 22 V   •   Capacitores de saída pré-carregados no degrau e vazios na rampa",
    )
    cab(a, "Mesmo degrau, controles diferentes (V)")
    calculo = abrir("degrau_nominal", PASTA.parent / "resultados")
    ti = abrir("lm_carga")
    a.axvline(1.5, color=GRIS, ls="--", lw=1)
    a.plot(
        calculo["tempo_s"] * 1000,
        calculo["out54"],
        lw=1.7,
        color=AZUL,
        label="Dois estágios, controle matemático",
    )
    a.plot(ti["tempo_s"] * 1000, ti["v54_V"], lw=1.3, color=MAR, label="LM5121, entrada fixa")
    a.set(xlim=(1.15, 4.5), ylim=(52.28, 54.36))
    legenda(a, "lower right")
    cab(b, "Carga inicial dos capacitores de saída (V)")
    ss = abrir("lm_rampa")
    b.axhline(54, ls="--", color=GRIS, lw=1)
    b.plot(ss["tempo_s"] * 1000, ss["v54_V"], color=COBRE, lw=1.7)
    pico = r["lm_rampa"]["tensao_V"]
    pos = (pico["t_max_s"] * 1e3, pico["max"])
    b.scatter(*pos, c=COBRE, s=25, zorder=3)
    b.annotate(
        f"{pos[1]:.2f} V".replace(".", ","),
        xy=pos,
        xytext=(0.71, 56),
        color=COBRE,
        weight="bold",
        arrowprops={"arrowstyle": "-", "color": COBRE},
    )
    b.set(xlim=(0, 6.5), ylim=(-1, 65))
    p = abrir("portas")
    tempo = 1e6 * (p["tempo_s"] - p["tempo_s"][0])
    cab(c, "Tensão entre porta e fonte de cada chave (V)", "Tempo a partir de 4,48 ms (µs)")
    c.plot(tempo, p["LO_V"], color=AZUL, lw=1.65, label="PQ17")
    c.plot(tempo, p["HO_menos_SW_V"], color=COBRE, lw=1.65, label="PQ16")
    c.set(xlim=(0, 12), ylim=(-1.1, 10.5))
    legenda(c, "upper right", 2)
    cab(d, "Corrente no indutor e no shunt (A)", "Tempo a partir de 4,48 ms (µs)")
    d.plot(tempo, p["XL2_A"], color=MAR, lw=2.7, label="XL2")
    d.plot(tempo, p["shunt_V"] / 0.03, color=UVA, lw=1.25, ls="--", label="Tensão no shunt / 30 mΩ")
    d.set(xlim=(0, 12), ylim=(0.91, 1.65))
    legenda(d, "upper right", 2)
    exportar(fig, "lm5121")


if __name__ == "__main__":
    gerar()
