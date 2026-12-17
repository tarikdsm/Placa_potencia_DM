"""Representação de Qoss por integração de segmentos lineares de Coss(V)."""

from pathlib import Path

import numpy as np

PASTA = Path(__file__).resolve().parent
BASE = PASTA.parent
RAIZ = BASE.parents[1]
TRABALHO = RAIZ / ".local" / "r09" / "micro"
RESULTADOS = PASTA / "resultados"
# Aproximação da figura 5 de HCI70R600, p. 3 (SemiHow, julho de 2021).
# As leituras são gráficas. A tabela na p. 2 dá 18 pF típicos a 400 V.
VOLTS = np.array([0, 10, 20, 30, 40, 50, 100, 200, 300, 400, 500, 600, 650, 700])
PF = np.array([3660, 965, 587, 392, 290, 60, 30, 24.6, 19.9, 18.9, 18.1, 17.3, 16.9, 16.2])
# Inclinação constante entre vértices, valor constante além dos extremos.
DELTA = np.diff(np.r_[0.0, np.diff(PF) / np.diff(VOLTS), 0.0])
# Caso: entrada eficaz, dispersão, modelo da capacitância, passo máximo
CASOS = {
    "carga": (127, 3.34, "q", 40),
    "fino": (127, 3.34, "q", 20),
    "alta": (230, 3.34, "q", 40),
    "dispersao": (127, 25, "q", 40),
    "linear": (127, 3.34, "18p", 40),
    "resistencia": (127, 3.34, "original", 40),
    "c2_baixa": (127, 25, "q", 40),
    "c2_alta": (127, 25, "q", 40),
    "extremos": (230, 25, "q", 40),
    "dispersao_fino": (127, 25, "q", 20),
    "precisao": (127, 3.34, "q", 10),
    "dispersao_precisao": (127, 25, "q", 10),
}


def carga_energia(v):
    """Integrais de C e V*C em cada intervalo, de 0 a v. Devolve nC e µJ."""
    if not 0 <= v <= VOLTS[-1]:
        raise ValueError("Tensão fora da faixa do gráfico")
    u = np.r_[VOLTS[VOLTS < v], float(v)]
    c = np.interp(u, VOLTS, PF)
    q = np.trapezoid(c, u)
    # Simpson é exato para o produto quadrático de v e C(v) em cada trecho.
    e = np.sum(np.diff(u) * (u[:-1] * c[:-1] + (u[:-1] + u[1:]) * (c[:-1] + c[1:]) + u[1:] * c[1:]) / 6)
    return q * 1e-3, e * 1e-6


def carga_spice(inicial):
    """Vc = Q em nC. Um capacitor de 1 nF produz dQ/dt, refletida na porta D-S."""
    q0 = carga_energia(inicial)[0]
    expressao = [f"Bq capq 0 V=1m*({PF[0]:g}*v(dreno,fonte)"]
    for x, a in zip(VOLTS, DELTA):
        expressao.append(f"+ {a / 2:+.14g}*max(0,v(dreno,fonte)-{x})^2")
    expressao[-1] += ")"
    expressao.extend(["Vsq capq q 0", f"Cq q 0 1n IC={q0:.14g}", "Fq dreno fonte Vsq 1"])
    return "\n".join(expressao)


def teste():
    # A fonte de medição flutua 15 V acima do zero. A tensão Vds vai de 0 a 700 e volta.
    return (
        "* Teste do integrador de carga de XQ1, rampa de 1 V/ns\n"
        "Vteste dreno fonte pwl(0 0 700n 700 1400n 0)\nVbase fonte 0 15\n"
        + carga_spice(0)
        + "\n.options method=gear maxord=2 reltol=1e-6\n"
        ".save v(dreno) v(fonte) i(Vteste) v(q)\n.tran .01n 1.4u 0 .01n\n.end\n"
    )


def trocar(t, origem, destino):
    if t.count(origem) != 1:
        raise ValueError(f"Rever modelo de referência, não foi possível substituir {origem}")
    return t.replace(origem, destino)


def entrada(nome):
    """Somente a chave e os parâmetros explícitos de cada caso mudam no circuito base."""
    if nome == "rampa":
        return teste()
    vac, lk, mod, passo = CASOS[nome]
    circuito = (BASE / "fonte.cir").read_text()
    for a, b in (
        ("VAC=127", f"VAC={vac}"),
        ("LK=3.34u", f"LK={lk}u"),
        ("Ron=.32", "Ron=.52"),
        ("Coss efetiva hipotetica.", "Caso " + nome + ", Ron = 0.52 ohm."),
        (".tran 40n {TEND} 0 40n", f".tran {passo}n {{TEND}} 0 {passo}n"),
    ):
        circuito = trocar(circuito, a, b)
    if mod != "original":
        # A Coss da ficha já inclui as junções de saída. Não contar outra Cjo de XQ1.
        elemento = carga_spice(vac * np.sqrt(2) - 3.4) if mod == "q" else "Coss dreno fonte 18p IC={VINI}"
        circuito = trocar(circuito, "Coss dreno fonte {CSW} IC={VINI}", elemento)
        circuito = trocar(circuito, "CSW=60p ", "")
        circuito = trocar(
            circuito, "Dxq fonte dreno Dbody", "Dxq fonte dreno Dprim\n.model Dprim D(Is=15n N=1.46 Rs=.033)"
        )
    if nome in ("c2_baixa", "c2_alta"):
        circuito = trocar(circuito, "CCL=2.2n", "CCL=1n" if nome == "c2_baixa" else "CCL=4.7n")
    if passo == 10:
        circuito = trocar(circuito, "reltol=.0004", "reltol=.0001")
        # Separa os pontos de quebra das rampas de 65 e 250 kHz por 1 ps.
        # Com ambos em t=0 o ngspice 42 interrompeu os dois testes em 5,2 ms.
        circuito = trocar(circuito, "Vrb rb 0 PULSE(0 1 0 ", "Vrb rb 0 PULSE(0 1 1p ")
        circuito = trocar(circuito, "Vblank blank 0 PULSE(0 1 8n ", "Vblank blank 0 PULSE(0 1 8.001n ")
    if passo == 20:
        circuito = trocar(circuito, "reltol=.0004", "reltol=.0002")
    ini, fim = circuito.index(".save "), circuito.index(".tran ")
    return (
        circuito[:ini]
        + ".save v(bus) v(dreno) v(fonte) v(gate) v(gram) v(out22) v(out54) i(Ldisp)\n"
        + circuito[fim:]
    )
