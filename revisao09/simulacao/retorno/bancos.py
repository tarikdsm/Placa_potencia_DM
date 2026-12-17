"""Testes diferenciais do fio preto, do retificador D6 e do possível supressor D11."""

import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
SPICE = PASTA.parent
RAIZ = SPICE.parents[1]
TRABALHO = RAIZ / ".local/r09/retorno"
RESULTADOS = PASTA / "resultados"
sys.path.append(str(SPICE / "microscopia"))
from chave import entrada, trocar
from porta import teste, trocar_canal

RESISTIVOS = {"referencia25": 25, "referencia50": 50}

# Rede em V, capacitância em paralelo em pF, modelo de XQ1, joelho @1 mA em V (0 = ausente).
CASOS = {
    "a127": (127, 150, "filme", 0),
    "b127": (127, 150, "filme", 100),
    "a230": (230, 150, "filme", 0),
    "b230": (230, 150, "filme", 100),
    "c230": (230, 150, "filme", 111),
    "a50p": (230, 50, "filme", 0),
    "b50p": (230, 50, "filme", 100),
    "a450p": (230, 450, "filme", 0),
    "b450p": (230, 450, "filme", 100),
    "aq127": (127, 150, "curva", 0),
    "bq127": (127, 150, "curva", 100),
    "aq230": (230, 150, "curva", 0),
    "bq230": (230, 150, "curva", 100),
    "cq230": (230, 150, "curva", 111),
    "ag230": (230, 150, "rg25", 0),
    "bg230": (230, 150, "rg25", 100),
    "ah230": (230, 150, "rg50", 0),
    "bh230": (230, 150, "rg50", 100),
    "ah127": (127, 150, "rg50", 0),
    "bh127": (127, 150, "rg50", 100),
    "ar230": (230, 150, "filme", 0),
    "ac230": (230, 150, "curva", 0),
    "at230": (230, 150, "filme", 0),
    "atq230": (230, 150, "curva", 0),
    "ath230": (230, 150, "rg50", 0),
    "af230": (230, 150, "filme", 0),
    "aqf230": (230, 150, "curva", 0),
    "ahf230": (230, 150, "rg50", 0),
    "a10": (230, 150, "filme", 0),
    "aq10": (230, 150, "curva", 0),
    "ah10": (230, 150, "rg50", 0),
    "ath10": (230, 150, "rg50", 0),
    "aq5": (230, 150, "curva", 0),
    "ah5": (230, 150, "rg50", 0),
    "ahs230": (230, 150, "rg50", 0),
    "aths230": (230, 150, "rg50", 0),
    "bq5": (230, 150, "curva", 100),
    "cq5": (230, 150, "curva", 111),
    "aq40p": (230, 150, "curva", 0),
    "aq20p": (230, 150, "curva", 0),
    "aq5l": (230, 150, "curva", 0),
    "aq10l": (230, 150, "curva", 0),
    "aq40t": (230, 150, "curva", 0),
    "aq2p5": (230, 150, "curva", 0),
    "ath5": (230, 150, "rg50", 0),
    "as230": (230, 150, "filme", 0),
    "bs230": (230, 150, "filme", 100),
    "asq230": (230, 150, "curva", 0),
    "ash230": (230, 150, "rg50", 0),
    "bsh230": (230, 150, "rg50", 100),
}


SL10 = {"as230", "bs230", "asq230", "ash230", "bsh230"}
ANALOGO = {"at230", "atq230", "ath230", "ath10", "ath5", "aths230"}
SUAVE = {"ahf230", "ah10", "ath10", "ah5", "ath5", "ahs230", "aths230"}
PASSOS = {
    **dict.fromkeys(["af230", "aqf230", "ahf230"], 20),
    **dict.fromkeys(["a10", "aq10", "ah10", "ath10"], 10),
    "aq5": 5,
    "ah5": 5,
    "bq5": 5,
    "cq5": 5,
    "aq20p": 20,
    "aq10l": 10,
    "aq5l": 5,
    "aq2p5": 2.5,
    "ath5": 5,
}
DEFASADOS = {"ahf230", "ah10", "ath10", "ah5", "ath5"}
ATRASO_PS = {
    n: (
        5500
        if n in DEFASADOS
        else 5000
        if n in SUAVE
        else 1
        if PASSOS.get(n, 40) <= 10 or n in {"aq40p", "aq20p", "aq40t"}
        else 0
    )
    for n in CASOS
}
TOL = {
    n: {40: ".0004", 20: ".0002", 10: ".0001", 5: ".00005", 2.5: ".000025"}[PASSOS.get(n, 40)] for n in CASOS
}
TOL.update(aq5l=".0004", aq10l=".0004", aq40t=".0001", aq2p5=".0004")


def netlist(nome):
    if nome in RESISTIVOS:
        return teste(RESISTIVOS[nome])
    vac, cp, xq, br = CASOS[nome]
    if xq == "filme":
        src = (SPICE / "fonte.cir").read_text()
        src = trocar(src, "VAC=127", f"VAC={vac}")
    else:
        src = entrada("carga" if vac == 127 else "alta")
        if xq.startswith("rg"):
            src = trocar_canal(src, vac, int(xq[2:]))
    if nome == "ar230":
        src = trocar(src, "Ron=.32", "Ron=.52")
    if nome == "ac230":
        src = trocar(src, "Ron=.52", "Ron=.32")
        src = trocar(src, "Ron = 0.52 ohm.", "Ron = 0.32 ohm.")
    if nome in ANALOGO:
        # Não modificar D108, que também usa Dret.
        src = trocar(
            src,
            "D6 sec preto Dret",
            "* Apenas comparacao com os valores tipicos de um retificador de 3 terminais.\n"
            "D6 sec preto Dalt\n"
            ".model Dalt D(Is=.3u N=1.13180338 Rs=.0249775 Cjo=1759.345p Vj=.48 M=.646051)",
        )
    if nome in SL10:
        src = trocar(
            src,
            "D6 sec preto Dret",
            "* Alternativa para D6 com dados tipicos do SL10T100 em TO-277B.\n"
            "D6 sec preto Dsl\n"
            ".model Dsl D(Is=1u N=1.02976248 Rs=.01638746 Cjo=4233.438p Vj=.48 M=.646051)",
        )
    passo = PASSOS.get(nome, 40)
    if TOL[nome] != ".0004":
        src = trocar(src, "reltol=.0004", "reltol=" + TOL[nome])
    if nome in SUAVE:
        # Deslocar os geradores do elevador por 5 ns. O período não muda.
        src = trocar(src, "Vrb rb 0 PULSE(0 1 0 ", "Vrb rb 0 PULSE(0 1 5n ")
        src = trocar(src, "Vblank blank 0 PULSE(0 1 8n ", "Vblank blank 0 PULSE(0 1 13n ")
    elif ATRASO_PS[nome] == 1:
        # Evitar as quebras simultâneas dos geradores na fronteira de 8 ms.
        src = trocar(src, "Vrb rb 0 PULSE(0 1 0 ", "Vrb rb 0 PULSE(0 1 1p ")
        src = trocar(src, "Vblank blank 0 PULSE(0 1 8n ", "Vblank blank 0 PULSE(0 1 8.001n ")
    if nome in SUAVE:
        # Eliminar o salto ideal na expressão dos comparadores. A transição
        # de 10 a 90% na rampa ascendente leva aproximadamente 1,7 ns.
        src = trocar(
            src,
            "Bgcmd gc 0 V=(v(rf)<v(df)) ? 1 : 0",
            "Vsync inicio 0 PULSE(0 1 0 2n 2n {0.7/FF} {1/FF})\n"
            "Bgcmd gc 0 V=v(inicio)*(.5+.5*tanh(20000*(v(df)-v(rf))))",
        )
        src = trocar(
            src,
            "Blo lo 0 V=((v(blank)>.5)&&(v(rb)>.005)&&(v(rb)<(v(db)-.005))) ? 1 : 0",
            "Blo lo 0 V=.5+.5*tanh(5000*min(v(blank)-.5,min(v(rb)-.005,v(db)-.005-v(rb))))",
        )
        src = trocar(
            src,
            "Bhi hi 0 V=((v(blank)>.5)&&(v(rb)<.995)&&(v(rb)>(v(db)+.005))) ? 1 : 0",
            "Bhi hi 0 V=.5+.5*tanh(5000*min(v(blank)-.5,min(.995-v(rb),v(rb)-v(db)-.005)))",
        )
    if nome in DEFASADOS:
        # Quebras separadas inclusive nas coincidências a cada 200 µs.
        src = trocar(src, "Vramp rf 0 PULSE(0 1 0 ", "Vramp rf 0 PULSE(0 1 100p ")
        src = trocar(src, "Vsync inicio 0 PULSE(0 1 0 ", "Vsync inicio 0 PULSE(0 1 250p ")
        src = trocar(src, "Vrb rb 0 PULSE(0 1 5n ", "Vrb rb 0 PULSE(0 1 5.5n ")
        src = trocar(src, "Vblank blank 0 PULSE(0 1 13n ", "Vblank blank 0 PULSE(0 1 13.5n ")
    bloco = (
        f"* Teste do retorno {nome}. Cp agrega as capacitancias externas a D6.\nCpar preto sec {cp}p IC=22\n"
    )
    if br:
        bloco += f"""* D11 candidato SMBJ90CA. Envoltoria linear, nao e um modelo de pulsos rapidos.
.param BR={br} RDYN={{(146-BR)/(4.1-.001)}} VK={{BR-.001*RDYN}}
Bdx preto dtvs I=(max(v(preto,sec)-VK,0)-max(-v(preto,sec)-VK,0))/RDYN
Vdx dtvs sec 0
"""
    src = trocar(src, "Cpar preto sec 150p IC=22", bloco)
    return (
        src[: src.index(".save ")]
        + ".save v(ret-sw) v(gate) v(out22) v(out54) i(Vsec)"
        + (" i(Vdx)" if br else "")
        + (" v(gsx) v(dsx)" if xq.startswith("rg") else "")
        + f"\n.tran {passo}n {{TEND}} 6m {passo}n uic\n.end\n"
    )
