"""Modelo exploratório para testar a sensibilidade à comutação não instantânea."""

import numpy as np
from chave import carga_spice, trocar


def transistor(v0, rg):
    """A saída de XQ1 recebe Cds = Coss - Cgd e a corrente de Cgd de volta pelo dreno."""
    return f"""* Hipotese XQ1, canal de nivel 1 mais capacitancias externas.
* Coss(Vds) integral conforme a figura 5. A parcela Qgd e reposicionada.
M1 dreno gx fonte fonte canal W=100u L=100u
.model canal NMOS(level=1 VTO=3.50 KP=4.5 RS=.01 RD=.475 LAMBDA=0)
Rg drv gx {rg}
Cgs gx fonte 677p IC=0
{carga_spice(v0)}
.func qm(v) {{.0031*v+3.464*(1-exp(-max(v,0)/10))+.48*min(v,0)}}
.param v0={v0:.14g}
Bde dsc 0 V=qm(v(dreno,fonte))
Vde dsc dsn 0
Cde dsn 0 1n IC={{qm(v0)}}
Fde dreno fonte Vde -1
Bdg dgc 0 V=qm(v(dreno,gx))
Vdgate dgc dgn 0
Cdg dgn 0 1n IC={{qm(v0)}}
Fdg dreno gx Vdgate 1
Bgs gsx 0 V=v(gx,fonte)
Bds dsx 0 V=v(dreno,fonte)
"""


def teste(rg=25):
    """Rede resistiva correspondente ao ensaio da figura 13. O tempo de borda é uma hipótese."""
    return f"""* XQ1 banco resistivo, Vdd 350 V, Rl 350 V / 3.3 A, excitacao 0 a 10 V.
Vdd bus 0 350
Vdrv drv 0 pulse(0 10 100n 1n 1n 600n 2u)
Vs fonte 0 0
Rl bus dreno {{350/3.3}}
{transistor(350, rg)}
.options method=gear maxord=2 reltol=.0004 gmin=1e-11 vntol=2u abstol=1n chgtol=2e-14
.save v(drv) v(gsx) v(dsx) i(Vdrv) i(Vdd)
.tran .1n 1250n 0 .1n uic
.end
"""


def trocar_canal(src, vac, rg):
    ini = src.index("Sxq dreno fonte")
    fim = src.index("Dxq fonte dreno", ini)
    src = src[:ini] + transistor(vac * np.sqrt(2) - 3.4, rg) + src[fim:]
    src = trocar(src, "Rg gc gate 30\nCg gate 0 180p IC=0", "Edr drv 0 gc 0 10\nEcmd gate 0 gc 0 1")
    return trocar(src, "itl4=100", "itl4=200 chgtol=2e-14")
