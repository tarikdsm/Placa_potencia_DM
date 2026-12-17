"""Estilo e grade comuns aos quatro painéis de simulação."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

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


def abrir(nome, base):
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


def exportar(fig, nome, base):
    fig.savefig(base / (nome + ".png"), dpi=148, facecolor="white")
    plt.close(fig)
