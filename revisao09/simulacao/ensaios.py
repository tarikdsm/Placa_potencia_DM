"""Executa cenários do ngspice e resume sinais no tempo físico, em unidades SI.
Use --lt para confrontar o LTspice. --reaproveitar exige o mesmo texto do circuito.
"""
import csv, re, math, json, sys, subprocess, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from lt import montar

HERE=Path(__file__).resolve().parent
TMP=HERE.parents[1]/'.local/r09/validacao'
TMP.mkdir(parents=True,exist_ok=True)
BASE=HERE/'resultados'
BASE.mkdir(exist_ok=True)
CASES={'nominal':{},'rede230':{'VAC':'230'},'limite':{'LK':'25u'}}
AC={'ac110':{'VAC':'110'},'ac127':{},'ac220':{'VAC':'220'},'ac230':{'VAC':'230','FC':'50'},
    'ac68':{'CB':'0.001u'},'ac42':{'POT':'42'},'ac100':{'VAC':'100','POT':'42','FC':'50'},
    'ac240':{'VAC':'240','POT':'42','FC':'50'}}
def raw(path):
    """O cabeçalho de arquivo incompleto após falha de convergência informa zero pontos."""
    with path.open('rb') as f:
        cols=[]
        ns=0
        while (s:=f.readline()) not in (b'',b'Binary:\n',b'Binary:\r\n'):
            if s.startswith(b'No. Points:'):ns=int(s.split(b':')[1])
            if s.startswith(b'\t'):
                name=s.split()[1].decode()
                cols.append(name[2:-1] if name.startswith(('i(','v(')) else name)
        assert ns>0 and len(cols)>1,(path,ns,cols)
        off=f.tell()
    ar=np.memmap(path,'<f8','r',offset=off,shape=(ns,len(cols)))
    assert np.isfinite(ar).all() and np.all(np.diff(ar[:,0])>0)
    return dict(zip(cols,ar.T))

def run(case):
    ac=case in AC
    params=AC[case] if ac else CASES[case]
    src=(HERE/('rede.cir' if ac else 'fonte.cir')).read_text()
    for k,v in params.items():
        src,n=re.subn(r'\b'+k+r'=[^ \n]+',k+'='+v,src,count=1)
        assert n==1,k
    inp=TMP/f'{case}.cir';log=TMP/f'{case}.log';res=TMP/f'{case}.raw'
    if not ('--reaproveitar' in sys.argv and inp.exists() and inp.read_text()==src and res.exists()
            and log.exists() and 'No. of Data Rows' in log.read_text(errors='replace')
            and res.stat().st_mtime>=inp.stat().st_mtime):
        print('ngspice •',case,flush=True)
        inp.write_text(src)
        subprocess.run(['ngspice','-b','-r',res.name,'-o',log.name,inp.name],cwd=TMP,
                       stdout=subprocess.DEVNULL,check=True,timeout=2700)
    a=raw(res)
    assert abs(a['time'][-1]-(.120 if ac else .008))<1e-9,case
    return a
def janela(a,t0,t1):
    t=a['time']
    i,j=np.searchsorted(t,[t0,t1])
    times=np.r_[t0,t[max(0,i):j],t1]
    return {name:np.interp(times,t,z) for name,z in a.items()}
def media(a,v):
    z=a[v] if isinstance(v,str) else v
    return float(np.trapezoid(np.asarray(z,dtype=float),a['time'])/np.ptp(a['time']))
def stats(a,k):
    return {'media':media(a,k),'min':minimo(a,k),'max':maximo(a,k),'pp':float(np.ptp(a[k]))}
def minimo(a,k):return float(a[k].min())
def maximo(a,k):return float(a[k].max())
def uniformizar(a,t0,t1,count,keys,name):
    t=np.linspace(t0,t1,count)
    cols=keys.split()
    out=np.column_stack([t]+[np.interp(t,a['time'],a[key]) for key in cols])
    np.savetxt(BASE/(name+'.csv'),out,fmt='%.9g',delimiter=';',header='tempo_s;'+';'.join(cols),comments='')
def longo(name,a):
    p=AC[name]
    f=float(p.get('FC','60'))
    an=janela(a,.12-3/f,.12)
    bus=an['bus']
    va=float(p.get('VAC','127'))
    power=float(p.get('POT','30'))
    cap=(68+float(p.get('CB','33u')[:-1]))*1e-6
    result={'Vef':va,'Hz':f,'consumo_W':power,'reservatorio_F':cap,'barramento_V':stats(an,'bus'),
            'ponte_pico_A':maximo(an,'vponte'),'entrada_W':media(an,'pin'),
            'eficaz_A':math.sqrt(media(an,an['vrede']**2)),
            'energia_max_J':.5*cap*float(bus.max()**2),
            'queda_sem_recarga_V':float(bus.max()-math.sqrt(bus.max()**2-power/(f*cap)))}
    result['FP']=result['entrada_W']/(result['eficaz_A']*va)
    assert result['entrada_W']>power
    assert 0<result['FP']<1.001
    uniformizar(a,.12-2/f,.12,1001,'rede bus vponte vrede',name)
    return result
def circuito(name,bat):
    a=janela(bat,.006,.008)
    b=janela(bat,.0008,.0014)
    c=janela(bat,.0015,.006)
    ini=janela(bat,.0002,.0005)
    u={n:stats(a,n) for n in ('bus','dreno','gram','bruto','ret-sw','out22','out54','med','lxl2','lmag','vcc','fonte','vsec','vaux')}
    # Partição dos ciclos em condução, transferência e repouso, evitando as bordas.
    lig=a['gate']>.98
    transf=(a['gate']<.02)&(a['vsec']>.16)&(a['ret-sw']<-.1)
    u['D_fly']=media(a,a['gate']>.5)
    u['D_boost']=media(a,a['lo'])
    for k in ('lo','hi'):
        bordas=a['time'][np.flatnonzero(np.diff(a[k])!=0)+1]
        u['flancos_'+k]=len(bordas)
        u['menor_intervalo_s_'+k]=float(np.min(np.diff(bordas)))
        assert 998<=len(bordas)<=1002 and np.min(np.diff(bordas))>5e-7
    u['sobreposicao_s']=float(np.trapezoid(a['lo']*a['hi'],a['time']))
    assert not np.any((a['glo']>.5)&(a['ghi']>.5))
    # Mede intervalos entre bordas, sem contar as extremidades da janela.
    bordas=np.flatnonzero(np.diff((a['glo']>.5)|(a['ghi']>.5)))+1
    pausas=np.diff(a['time'][bordas])[~((a['glo']>.5)|(a['ghi']>.5))[bordas[:-1]]]
    u['tempo_morto_min_s']=float(pausas.min())
    u['tempo_morto_mediano_s']=float(np.median(pausas))
    u['carga_22_W']=media(a,a['out22']**2/44)
    u['carga_54_W']=media(a,a['out54']**2*(1/180+1/270))
    u['perda_grampo_W']=media(a,a['gram']**2/130500)
    # Medianas com pesos temporais para compensar o passo variável do simulador.
    dt=np.diff(a['time'])
    pesos=np.r_[dt[0],dt[:-1]+dt[1:],dt[-1]]*.5
    def mediana(tag,mask):
        y=a[tag][mask]
        idx=np.argsort(y)
        acumulada=np.cumsum(pesos[mask][idx])
        return float(y[idx[np.searchsorted(acumulada,acumulada[-1]*.5)]])
    u['Isec_desligada_A']=mediana('vsec',transf)
    u['Vpreto_ligada_V']=mediana('ret-sw',lig)
    u['Vpreto_transferencia_V']=mediana('ret-sw',transf)
    u['Isec_ligada_A']=mediana('vsec',lig)
    u['fracao_conducao_sec_com_primario']=media(a,lig&(a['ret-sw']<-.1)&(a['vsec']>.16))
    for v in ['out22','out54']:
        u[v]['inicial']=media(ini,v)
        u[v]['antes']=media(b,v)
        u[v]['min_degrau']=minimo(c,v)
        u[v]['tempo_minimo_s']=float(c['time'][np.argmin(c[v])])
    u['Vshunt_pico_previsto']=u['lxl2']['max']*.03
    u['amostras']=len(bat['time'])
    assert u['sobreposicao_s']<1e-10 and u['tempo_morto_min_s']>10e-9
    assert u['Vpreto_ligada_V']>22 and u['Vpreto_transferencia_V']<0
    assert u['Isec_desligada_A']>.1 and abs(u['Isec_ligada_A'])<.1
    assert 19<u['out22']['media']<25 and 50<u['out54']['media']<58
    uniformizar(bat,0,.008,2001,'bus out22 out54 vcc pul','degrau_'+name)
    uniformizar(bat,.0076,.0076+3/65000,3073,'bus gate dreno fonte gram lmag ldisp vsec vaux bruto ret-sw out22','fly_'+name)
    # Conservar as amostras adaptativas do maior pico. A janela uniforme acima
    # serve para observar ciclos completos e pode deixar de fora um extremo estreito.
    tmax=a['time'][np.argmax(a['dreno'])]
    queda=np.flatnonzero(np.diff(a['gate']>.5))+1
    desc=queda[(a['gate'][queda]<.5)&(a['time'][queda]<tmax)]
    i=desc[-1]
    origem=np.interp(.5,a['gate'][i-1:i+1][::-1],a['time'][i-1:i+1][::-1])
    interval=(a['time']>=origem-.60e-6)&(a['time']<=origem+2.30e-6)
    arr=np.column_stack((a['time'][interval],(a['time'][interval]-origem)*1e6,
                         a['gate'][interval],a['dreno'][interval],a['gram'][interval]))
    assert np.max(arr[:,3])==u['dreno']['max']
    np.savetxt(BASE/('pico_'+name+'.csv'),arr,fmt='%.12g',delimiter=';',
               header='tempo_s;apos_abertura_us;gate;dreno;gram',comments='')
    if name=='nominal':
        uniformizar(bat,.0076,.0076+4/250000,2561,'bruto lo hi lxl2 med no-sw out54','elevador')
        uniformizar(bat,.00760227,.00760263,361,'glo ghi lo hi no-sw','pausa')
    return u
def lt(nominal):
    montar()
    path=TMP/'confronto.cir'
    source=HERE/'Fonte_LTspice.cir'
    log=path.with_suffix('.log')
    if not ('--reaproveitar' in sys.argv and path.exists() and source.read_bytes()==path.read_bytes() and log.exists()
            and 'v22avg: AVG' in log.read_text(errors='ignore')):
        shutil.copyfile(source,path)
        subprocess.run(['ltspice','-b',str(path)],check=True,timeout=1800)
    vals={}
    data=log.read_text(errors='ignore')
    for k,v in re.findall(r'^(\w+): [A-Z]+\(.*?\)=([\d.e+-]+) FROM',data,flags=re.M):
        vals[k]=float(v)
    assert len(vals)==8, data[-400:]
    keys=dict(v22avg=('out22','media'),v54avg=('out54','media'),vdrpk=('dreno','max'),
              vauxavg=('vcc','media'),v54min=('out54','min_degrau'),ipk=('lxl2','max'),
              v22ini=('out22','inicial'),v54ini=('out54','inicial'))
    out={}
    for k,(campo,op) in keys.items():
        valor=nominal[campo][op]
        out[k]=dict(ngspice=valor,ltspice=vals[k],diferenca_pct=100*(vals[k]/valor-1))
    return out
def analitico():
    rows=[]
    for vrms in [100,110,127,220,230,240]:
        for lp in (630e-6,706.4e-6,770e-6):
            for f in (50e3,65e3,100e3):
                for P in (20,30,42):
                    vm=vrms*math.sqrt(2)-1.6
                    V=np.sqrt(vm**2-2*P/(120*101e-6))
                    I=np.sqrt(2*P/(f*lp))
                    Vr=(22+.55)*31/4
                    d=I*lp*f/V
                    r=I*lp*f/Vr
                    rows.append((vrms,lp,f,P,V,I,d,r,d+r,'DCM' if d+r<1 else 'fora de DCM'))
    with (BASE/'limites_dcm.csv').open('w',newline='') as f:
        c=csv.writer(f,delimiter=';',lineterminator='\n')
        c.writerow('VAC LP_H F_Hz P_W Vmin_V Ipk_A D_ativo D_descarga soma regime_ideal'.split())
        c.writerows(rows)
    return {'relacao':31/4,'refletida_V':(22+.55)*31/4,'Vaux_V':(22+.55)*3/4-.55,
            'duty_boost':1-22/54,'deltaI_A':22*(1-22/54)/120e-6/250e3,
            'pico_limite_A':[u/.03 for u in [.0655,.075,.0875]],'casos_dcm':len(rows),
            'fora_dcm':sum(x[-1]!='DCM' for x in rows)}
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        ac={k:longo(k,a) for k,a in zip(AC,pool.map(run,AC))}
        dados={k:circuito(k,a) for k,a in zip(CASES,pool.map(run,CASES))}
    out={'analitico':analitico(),'rede':ac,'chaveamento':dados}
    if '--lt' in sys.argv:out['comparacao']=lt(dados['nominal'])
    dest=BASE/'resumo.json'
    dest.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    for n,u in dados.items():
        print(n,*(f"{v} {u[v]['media']:.3f} V" for v in ['out22','out54']),f"pico do dreno {u['dreno']['max']:.1f} V")
    print('Resultados em',dest.relative_to(HERE))
