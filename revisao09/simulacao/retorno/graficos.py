"""Comparação de D6 e D11 com diferentes representações do canal de XQ1."""

import sys

from bancos import RESULTADOS, SPICE

sys.path.append(str(SPICE))
from paineis import AZUL, COBRE, GRIS, MAR, UVA, abrir, cab, exportar, legenda, plano


def gerar(r):
    fig, (a, b, c, d) = plano(
        "O que limita a tensão no fio preto?",
        "D6   /   tensão inversa referida a SEC   •   230 V de entrada   •   Passo máx. de 40 ns   •   150 pF adicionais, exceto ao variar C",
    )
    m = abrir("modelos", RESULTADOS)
    s = abrir("supressor", RESULTADOS)
    h = abrir("chaves", RESULTADOS)
    ret = r["retorno"]
    cab(a, "O efeito de XQ1, sem D11 (V)", "Tempo após o início do ciclo (ns)")
    for nome, cor, label, ls in [
        ("a230", COBRE, "Filme", "-"),
        ("aq230", AZUL, "Coss variável", "--"),
        ("ah230", MAR, "Canal e porta · 50 Ω", "-"),
    ]:
        a.plot(m["tempo_ns"], m[nome + "_inversa_V"], label=label, color=cor, ls=ls, lw=1.75)
    a.axhline(100, color=GRIS, lw=0.9, ls=":")
    a.set(xlim=(0, 130), ylim=(-5, 165))
    legenda(a, "upper center", 3)
    cab(b, "D11 com a chave do filme (V)", "Tempo após o início do ciclo (ns)")
    for nome, cor, label, ls in [
        ("a230", COBRE, "Sem limitação", "-"),
        ("c230", UVA, "111 V a 1 mA", ":"),
        ("b230", MAR, "100 V a 1 mA", "--"),
    ]:
        b.plot(s["tempo_ns"], s[nome + "_inversa_V"], label=label, color=cor, ls=ls, lw=2)
    b.set(xlim=(5, 23), ylim=(0, 150))
    legenda(b, "upper right")
    cab(c, "Pico com a chave do filme (V)", "Capacitância em paralelo com D6 (pF)")
    for letra, cor, label, ls in [("a", COBRE, "Sem limitação", "-"), ("b", MAR, "100 V a 1 mA", "--")]:
        serie = [ret[letra + n] for n in ("50p", "230", "450p")]
        c.plot(
            [p["Cp_pF"] for p in serie],
            [p["V_inversa_max"] for p in serie],
            ls=ls,
            color=cor,
            marker="o",
            ms=6,
            lw=2,
            label=label,
        )
    c.set(ylim=(109, 130), xticks=[50, 150, 450])
    legenda(c, "center", 2)
    cab(d, "Pulsos no ramo proposto para D11 (A)", "Tempo após o início do ciclo (ns)")
    d.plot(s["tempo_ns"], s["b230_D11_A"], color=MAR, label="100 V a 1 mA", lw=2)
    d.plot(s["tempo_ns"], s["c230_D11_A"], color=UVA, label="111 V a 1 mA", lw=2, ls="--")
    d.set(xlim=(5, 23), ylim=(-0.05, 1.5))
    legenda(d, "upper right")
    exportar(fig, "retorno", RESULTADOS)

    fig, (a, b, c, d) = plano(
        "A passagem de corrente em XQ1 leva tempo",
        "Entrada de 230 V   •   Porta de 10 V   •   D11 ausente   •   Passo máx. de 40 ns na fonte e 0,1 ns no ensaio resistivo",
    )
    eixo = "Tempo após o início do ciclo (ns)"
    cab(a, "Porta em relação à fonte (V)", eixo)
    cab(b, "Dreno em relação à fonte (V)", eixo)
    cab(c, "Reflexo no fio preto (V)", eixo)
    for ax, col in [(a, "gsx_V"), (b, "dsx_V"), (c, "inversa_V")]:
        if ax == c:
            ax.plot(m["tempo_ns"], m["a230_inversa_V"], label="Filme", color=COBRE, ls=":", lw=1.7)
        for nome, cor, label, ls in [("ag230", AZUL, "25 Ω", "--"), ("ah230", MAR, "50 Ω", "-")]:
            ax.plot(h["tempo_ns"], h[nome + "_" + col], label=label, color=cor, ls=ls, lw=2)
        ax.set_xlim(0, 165)
    legenda(a, "lower right", 2)
    legenda(b, "upper right", 2)
    legenda(c, "upper right", 3)
    c.set_ylim(-5, 160)
    cab(d, "Tempos no ensaio com carga resistiva (ns)", "Bancada de comparação da figura 13, a 350 V")
    for nome, cor, label, pos in [
        ("referencia25", AZUL, "25 Ω", -0.24),
        ("referencia50", MAR, "50 Ω", 0),
        (None, COBRE, "Ficha · 25 Ω", 0.24),
    ]:
        vals = (
            [r["resistivo"][nome][k] for k in ("td_on_ns", "tr_ns", "td_off_ns", "tf_ns")]
            if nome
            else [25, 19, 87, 18]
        )
        d.bar([k + pos for k in range(4)], vals, width=0.22, color=cor, label=label)
    d.set(
        xticks=list(range(4)),
        xticklabels=["Atraso ao ligar", "Subida", "Atraso ao abrir", "Descida"],
        ylim=(0, 110),
    )
    legenda(d, "upper left")
    exportar(fig, "comutacao", RESULTADOS)

    fig, (a, b, c, d) = plano(
        "O pico em D6 muda com a precisão do cálculo?",
        "Entrada de 230 V   •   Dret e 150 pF em paralelo   •   Sem D11   •   Passo máximo e tolerância relativa variam juntos",
    )
    pr = abrir("precisao", RESULTADOS)
    for ax, title, pares in [
        (a, "Chave com capacitância fixa (V)", [("a230", COBRE, "40 ns", "-"), ("a10", AZUL, "10 ns", "--")]),
        (
            b,
            "Chave com capacitância variável (V)",
            [
                ("aq230", COBRE, "40 ns", "-"),
                ("aqf230", UVA, "20 ns", ":"),
                ("aq10", AZUL, "10 ns", "--"),
                ("aq5", MAR, "5 ns", "-"),
            ],
        ),
    ]:
        cab(ax, title, eixo)
        for nome, cor, label, ls in pares:
            ax.plot(pr["tempo_ns"], pr[nome + "_inversa_V"], label=label, color=cor, ls=ls, lw=1.9)
        ax.axhline(100, color=GRIS, lw=0.9, ls=":")
        ax.set(xlim=(4, 35), ylim=(0, 152))
        legenda(ax, "upper center", len(pares))
    chaves = ["aq230", "aqf230", "aq10", "aq5"]
    cores = [COBRE, UVA, AZUL, MAR]
    for ax, titulo, col, lim in [
        (c, "Coss variável · maior pico em 130 ciclos (V)", "V_inversa_max", 138),
        (d, "Coss variável · ciclos com pico acima de 100 V", "ciclos_acima_100V", 155),
    ]:
        cab(ax, titulo, "Passo máximo (ns)")
        alturas = [ret[n][col] for n in chaves]
        ax.bar(range(4), alturas, color=cores, width=0.56)
        for i, y in enumerate(alturas):
            txt = f"{y:.2f}".replace(".", ",") if ax == c else str(y)
            ax.text(i, y + 4, txt, ha="center", fontsize=11, weight="bold", color=cores[i])
        ax.set(xticks=range(4), xticklabels=[str(ret[n]["passo_max_ns"]) for n in chaves], ylim=(0, lim))
    c.axhline(100, color=GRIS, lw=0.9, ls=":")
    exportar(fig, "precisao", RESULTADOS)

    # D6 e os dois retificadores usados como limites de comparação.
    import numpy as np
    from retificadores import FICHAS, VT

    fig, (a, b, c, d) = plano(
        "O que a inscrição 10T100 permite comparar?",
        "D6   /   dois ajustes de catálogo e um modelo inicial   •   Entrada de 230 V   •   Máximo de 40 ns   •   Sem D11",
    )
    cab(a, "Queda direta (V)", "Corrente (A)")
    cab(b, "Capacitância de junção (pF)", "Tensão inversa (V)")
    cab(c, "Maior pico no fio preto (V)", "Modelo de XQ1")
    cab(d, "Porta com 50 Ω e três modelos de D6 (V)", eixo)
    i = np.linspace(0.02, 10, 600)
    vr = np.linspace(0, 25, 1000)
    mod = {
        "Dret": {"Is_A": 1e-6, "N": 1.18, "Rs_ohm": 0.021, "Cjo_pF": 95, "Vj_V": 0.48, "M": 0.38},
        **r["ajuste_D6"],
    }
    alt = abrir("retificadores", RESULTADOS)
    sl = abrir("comparar_sl", RESULTADOS)
    for k, (nome, leg, cor, pref, ts, ls) in enumerate(
        [
            ("Dret", "Inicial", COBRE, "a", alt, ":"),
            ("Dalt", "PMEG", AZUL, "at", alt, "--"),
            ("Dsl", "SL10T100", MAR, "as", sl, "-"),
        ]
    ):
        p = mod[nome]
        a.plot(i, p["N"] * VT * np.log1p(i / p["Is_A"]) + i * p["Rs_ohm"], ls=ls, lw=2, color=cor, label=leg)
        b.plot(vr, p["Cjo_pF"] / (1 + vr / p["Vj_V"]) ** p["M"], ls=ls, lw=2, color=cor, label=leg)
        if nome in FICHAS:
            _, amp, mv, pf = FICHAS[nome]
            a.scatter(amp, np.array(mv) * 0.001, s=23, color=cor)
            b.scatter(*zip(*pf), s=23, color=cor)
        alturas = [ret[pref + u]["V_inversa_max"] for u in ["230", "q230", "h230"]]
        c.bar(np.arange(3) + (k - 1) * 0.24, alturas, width=0.215, color=cor, label=leg)
        d.plot(ts["tempo_ns"], ts[pref + "h230_inversa_V"], ls=ls, lw=2, color=cor, label=leg)
    a.set(ylim=(0.2, 0.85))
    b.set(xlim=(0, 14), ylim=(0, 4550))
    c.set(xticks=range(3), xticklabels=["Filme", "Coss variável", "Canal e porta"], ylim=(0, 191))
    d.set(xlim=(0, 180), ylim=(-5, 173))
    for ax in [c, d]:
        ax.axhline(100, color=GRIS, lw=0.95, ls=":")
    legenda(a, "lower right")
    legenda(b, "upper right")
    legenda(c, "upper center", 3)
    legenda(d, "upper center", 3)
    exportar(fig, "diodos", RESULTADOS)
