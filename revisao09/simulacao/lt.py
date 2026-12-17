"""Cria uma versão do modelo comutado para LTspice, para comparação independente."""
from pathlib import Path
import re
BASE=Path(__file__).resolve().parent
def montar():
    s=(BASE/'fonte.cir').read_text()
    s=s.replace('ngspice 42','LTspice 26').replace('&&','&').replace('SIN(0 ', 'SINE(0 ')
    s=s.replace('ret-sw','vret').replace('no-sw','vsw')
    s=re.sub(r'V=(.+) \? 1 : 0',r'V=if(\1,1,0)',s)
    s=s.replace('method=gear maxord=2','method=gear plotwinsize=0').replace(' itl4=100','')
    s=s.replace('.end','''.meas tran V22avg AVG V(out22) FROM 6m TO 8m
.meas tran V54avg AVG V(out54) FROM 6m TO 8m
.meas tran Vdrpk MAX V(dreno) FROM 6m TO 8m
.meas tran Vauxavg AVG V(vcc) FROM 6m TO 8m
.meas tran V54min MIN V(out54) FROM 1.5m TO 6m
.meas tran Ipk MAX I(Lxl2) FROM 6m TO 8m
.meas tran V22ini AVG V(out22) FROM 200u TO 500u
.meas tran V54ini AVG V(out54) FROM 200u TO 500u
.end''')
    (BASE/'Fonte_LTspice.cir').write_text(s)
if __name__=='__main__':montar()
