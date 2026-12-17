"""Gráficos dos ensaios de M11 a M14."""

import sys

import numpy as np
from chave import BASE, PF, RESULTADOS, VOLTS, carga_energia
from filtro import FILTROS
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, str(BASE))
from paineis import (
    AZUL,
    COBRE,
    GRIS,
    MAR,
    TINTA,
    UVA,
    abrir,
    cab,
    exportar,
    legenda,
    plano,
)


def filtro():
    fig, (a, b, c, d) = plano(
        "Os dois capacitores cinza no filtro de entrada",
        "C23 de 330 nF   •   XC5 de 100 nF   •   Análise diferencial com a indutância da malha como variável",
    )
    ft = abrir("filtro", RESULTADOS)
    freq = ft["frequencia_Hz"] / 1e3
    for ax, titulo in zip(
        [a, b, c, d],
        [
            "Perda de inserção com dois portos de 50 Ω (dB)",
            "Detalhe na região de 65 a 250 kHz (dB)",
            "Troca de posição, 50 Ω nas duas pontas (dB)",
            "Troca de posição, 2 Ω na entrada e 500 Ω na saída (dB)",
        ],
    ):
        cab(ax, titulo, "Frequência (kHz)")
        ax.set_xscale("log")
        ax.minorticks_off()
        ax.set_xlim((30, 400) if ax is b else (1, 1000))
        ax.set_xticks([30, 50, 65, 100, 150, 250, 400] if ax is b else [1, 3, 10, 30, 100, 300, 1000])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
    for ax in [a, b]:
        for caso, cor in [("baixo", AZUL), ("medio", MAR), ("alto", COBRE)]:
            ax.plot(freq, ft[caso + "_dB"], label=f"{FILTROS[caso][0]} µH", lw=2, color=cor)
        if ax is b:
            for f in [65, 150, 250]:
                ax.axvline(f, color=GRIS, lw=0.7, ls="--")
        ax.set_ylim(-2, 94 if ax is a else 66)
        legenda(ax, "upper left", 3)
    for ax, original, invertido in [(c, "medio", "troca"), (d, "assim", "inverso")]:
        ax.plot(freq, ft[original + "_dB"], label="330 nF primeiro", lw=3.2, color=MAR)
        ax.plot(freq, ft[invertido + "_dB"], label="100 nF primeiro", lw=1.8, color=UVA, ls="--")
        ax.set_ylim(-4 if ax is c else -15, 82 if ax is c else 69)
        ax.axhline(0, color=GRIS, lw=0.7, alpha=0.6)
        legenda(ax, "upper left", 2)
        ax.text(0.03, 0.74, "Malha de 20 µH", color=GRIS, transform=ax.transAxes, fontsize=10.5)
    exportar(fig, "entrada", RESULTADOS)


def gerar(r):
    filtro()
    fig, (a, b, c, d) = plano(
        "Quanto a capacitância de XQ1 altera o pico?",
        "HCI70R600 como hipótese   •   Integração da curva típica   •   Modelo de comutação simplificado",
    )
    cab(a, "Capacitância de saída da chave (pF)", "Tensão entre dreno e fonte (V)")
    a.set_yscale("log")
    a.set_yticks([10, 30, 100, 300, 1000, 3000])
    a.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
    a.minorticks_off()
    x = np.linspace(0, 700, 1401)
    a.plot(x, np.interp(x, VOLTS, PF), lw=2, color=MAR)
    a.scatter(VOLTS, PF, s=18, color=MAR, zorder=3)
    a.annotate(
        "Cerca de 19 pF a 400 V",
        xy=(400, 18.9),
        xytext=(182, 269),
        color=TINTA,
        arrowprops={"arrowstyle": "-", "color": GRIS},
    )
    a.set(xlim=(0, 700), ylim=(9, 4500))
    cab(b, "Carga acumulada ao elevar a tensão (nC)", "Tensão entre dreno e fonte (V)")
    x = np.arange(701)
    y = [carga_energia(v)[0] for v in x]
    b.plot(x, y, color=MAR, lw=2.5, label="Curva de saída")
    b.plot(x, x * 0.018, color=COBRE, lw=1.75, ls="--", label="18 pF constantes")
    b.set(xlim=(0, 700), ylim=(-1, 64))
    b.scatter([400], [y[400]], color=MAR, s=26, zorder=3)
    b.annotate(
        "50,1 nC",
        xy=(400, y[400]),
        xytext=(452, 35),
        color=TINTA,
        arrowprops={"arrowstyle": "-", "color": GRIS},
    )
    legenda(b, "center", 1)
    for ax, caso, velho, tag in [(c, "carga", "nominal", "3,34"), (d, "dispersao", "limite", "25")]:
        cab(ax, f"Pico no dreno a 127 V com dispersão de {tag} µH (V)", "Tempo desde a abertura (µs)")
        for nome, pasta, cor, label in [
            (velho, BASE / "resultados", AZUL, "Filme"),
            (caso, RESULTADOS, COBRE, "Com curva de saída"),
        ]:
            arr = abrir("pico_" + nome, pasta)
            ax.plot(arr["apos_abertura_us"], arr["dreno"], color=cor, lw=1.8, label=label)
        medida = r["chave"][caso]
        pico = medida["pico_dreno_V"]
        ax.set(xlim=(-0.05, 0.64), ylim=(-12, 550 if ax is c else 860))
        ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
        ax.annotate(
            f"{pico:.1f} V".replace(".", ","),
            xy=(medida["apos_abertura_ns"] / 1e3, pico),
            xytext=(0.138 if ax is c else 0.186, pico * 1.08),
            color=COBRE,
            weight="bold",
            arrowprops={"arrowstyle": "-", "color": COBRE},
        )
        legenda(ax, "upper right")
    exportar(fig, "chave", RESULTADOS)
