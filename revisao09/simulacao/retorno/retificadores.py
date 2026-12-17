"""Confere os dois modelos de comparação de D6 usando os pontos de catálogo."""

import re

import numpy as np
from bancos import ANALOGO, CASOS, SL10, netlist

VJ = 0.48
VT = 8.617333262145e-5 * 300.15
M = np.log(850 / 240) / np.log((10 + VJ) / (1 + VJ))
# Modelo, hipótese de Is, três a cinco pontos típicos de queda direta,
# e pares V/pF da capacitância de junção em polarização inversa.
FICHAS = {
    "Dalt": (3e-7, [1, 3, 5, 8, 10], [460, 545, 620, 705, 750], [(1, 850), (10, 240)]),
    "Dsl": (1e-6, [1, 5, 10], [380, 500, 590], [(4, 1000)]),
}


def conferir():
    ajustes = {}
    for modelo, (is_, amperes, mv, pontos) in FICHAS.items():
        i = np.array(amperes)
        a = np.column_stack([VT * np.log1p(i / is_), i])
        n, rs = np.linalg.lstsq(a, np.array(mv) / 1000, rcond=None)[0]
        vr, pf = pontos[0]
        cjo = pf * (1 + vr / VJ) ** M
        res = np.abs(a @ [n, rs] * 1000 - mv)
        if res.max() > 9:
            raise ValueError("Rever o ajuste direto de " + modelo)
        ajustes[modelo] = {
            "Is_A": is_,
            "N": float(n),
            "Rs_ohm": float(rs),
            "Vj_V": VJ,
            "Cjo_pF": float(cjo),
            "M": float(M),
            "residuo_max_mV": float(res.max()),
            "ajuste_direto": [
                {"I_A": ia, "Vf_mV": vf, "erro_abs_mV": float(erro)}
                for ia, vf, erro in zip(amperes, mv, res, strict=True)
            ],
            "Cj_pF": {str(v): c for v, c in pontos},
        }
    for nome in CASOS:
        modelo = "Dalt" if nome in ANALOGO else "Dsl" if nome in SL10 else "Dret"
        src = netlist(nome)
        if ("D6 sec preto " + modelo + "\n") not in src or "D108 sec lin Dret\n" not in src:
            raise ValueError("Topologia de D6 ou D108 alterada em " + nome)
        if modelo == "Dret":
            continue
        m = re.search(
            r"\.model "
            + modelo
            + r" D\(Is=([.\d]+)u N=([.\d]+) Rs=([.\d]+) Cjo=([.\d]+)p Vj=([.\d]+) M=([.\d]+)\)",
            src,
        )
        if not m:
            raise ValueError("Parâmetros de " + modelo + " ausentes em " + nome)
        micro, n, rs, cjo, vj, expo = map(float, m.groups())
        alvo = ajustes[modelo]
        if not np.allclose(
            [micro * 1e-6, n, rs, cjo, vj, expo],
            [alvo[k] for k in ("Is_A", "N", "Rs_ohm", "Cjo_pF", "Vj_V", "M")],
            rtol=1e-6,
            atol=1e-13,
        ):
            raise ValueError("Ajuste e netlist discordam em " + nome)
        for vr, pf in FICHAS[modelo][-1]:
            if abs(cjo / (1 + vr / vj) ** expo - pf) > 0.001:
                raise ValueError("Capacitância divergente em " + nome)
    return ajustes
