"""Compara cenários virtuais, sem sobrescrever os circuitos base."""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from spicelib import RawRead

aqui = Path(__file__).resolve().parent
runner = aqui.parent / "plugins/kicad-happy/skills/spice/scripts/run_external_deck.py"
tabela = []

def ensaio(modelo, parametro, valor, trecho, novo, tempo, sinal):
    with TemporaryDirectory(prefix="udr_spice_") as work:
        arq = Path(work) / "cenario.cir"
        original = (aqui / (modelo+".cir")).read_text(encoding="utf-8")
        if original.count(trecho) != 1:
            raise ValueError("Confira o parâmetro " + trecho)
        arq.write_text(original.replace(trecho,novo), encoding="ascii")
        subprocess.run([sys.executable,"-B","-X","utf8",str(runner),"--simulator","ltspice",
                        "--timeout","80",str(arq)], check=True,stdout=subprocess.PIPE)
        log = arq.with_suffix(".log").read_text(encoding="latin-1")
        medias = {k:float(v) for k,v in re.findall(r"^(\w+): .+?=([0-9eE.+-]+) FROM",log,re.M)}
        assert "ripple" in medias and "vmedio" in medias
        bruto = RawRead(str(arq.with_suffix(".raw")))
        t=np.abs(bruto.get_trace("time").get_wave())
        assert t[-1]>=tempo[1]-1e-10
        y=np.interp(np.linspace(*tempo,401),t,bruto.get_trace(sinal).get_wave())
        tabela.append(dict(modelo=modelo,parametro=parametro,valor=valor,
                          media=medias["vmedio"],ripple=medias["ripple"],
                          minimo=float(min(y)),maximo=float(max(y)),curva=y.round(6).tolist()))
        print(modelo,valor,medias["vmedio"],flush=True)

for c in [33,47,68,101,150]:
    ensaio("entrada","Cbus (uF)",c,"bus 0 68u",f"bus 0 {c}u",(.15,.20),"V(bus)")
for modelo in ("elevador","sincrono"):
    for d in [.50,.55,.59259259,.62]:
        ensaio(modelo,"Duty (%)",round(100*d,4),"Duty=0.59259259",f"Duty={d}",(.031984,.032),"I(Lmag)")
colunas=[k for k in tabela[0] if k!="curva"]
with (aqui/"variacoes.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";")
    w.writerow(["modelo","parametro","valor","Vmedia_V","ondulacao_Vpp","min_amostra_V_ou_A","max_amostra_V_ou_A"])
    for item in tabela:
        w.writerow([str(item[k]).replace(".",",") for k in colunas])
(aqui/"variacoes.js").write_text("const ensaios = "+json.dumps(tabela)+";\n",encoding="utf-8")
