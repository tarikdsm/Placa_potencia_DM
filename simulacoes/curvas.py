"""Exporta os recortes exibidos no vídeo. Execute depois dos ensaios A e C."""
import json
from pathlib import Path
import numpy as np
from spicelib import RawRead

BASE = Path(__file__).resolve().parent

def amostra(nome, inicio, fim, sinais, passos):
    bruto = RawRead(str(BASE / (nome + ".raw")))
    t = np.abs(bruto.get_trace("time").get_wave())
    assert np.min(np.diff(t)) >= -1e-12 and t[-1] >= fim - 1e-10
    x = np.linspace(inicio, fim, passos + 1)
    return {s: np.interp(x, t, bruto.get_trace(s).get_wave()).round(6).tolist() for s in sinais}

rede = amostra("entrada", 0.15, 0.2, ["V(entrada)", "V(bus)"], 600)
boost = amostra("sincrono", 0.031984, 0.032, ["I(Lmag)", "V(pwm)"], 400)
assert 152 < max(rede["V(bus)"]) < 155 and 0.94 < max(boost["I(Lmag)"]) < 0.96
(BASE / "curvas.json").write_text(json.dumps({"rede": rede, "boost": boost}), encoding="utf-8")
print("Rede e barramento, 150 a 200 ms. PWM e corrente, 31,984 a 32,000 ms.")
