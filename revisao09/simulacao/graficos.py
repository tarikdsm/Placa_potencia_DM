"""Figuras estáticas reproduzíveis com os dados do ngspice."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from pathlib import Path
BASE=Path(__file__).resolve().parent/'resultados'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,
 'axes.spines.left':False,'axes.spines.right':False,'axes.spines.bottom':False})
ink='#143146';soft='#436278';teal='#007d76';orange='#c35a19';blue='#2c58b2';purple='#8953a4'
br=FuncFormatter(lambda n,_:f'{n:g}'.replace('.',','))
def data(t):
    p=BASE/(t+'.csv')
    with p.open() as f:
        keys=f.readline().strip().split(';')
        arr=np.loadtxt(f,delimiter=';').T
    a=dict(zip(keys,arr))
    a['t']=a['tempo_s']-a['tempo_s'][0]
    return a
def plan(title,sub):
    global fig,axes
    fig=plt.figure(figsize=(12,8))
    fig.text(.075,.932,title,fontsize=22,fontweight='bold',color=ink)
    fig.text(.077,.891,sub,fontsize=12,color=soft)
    fig.text(.077,.034,'UDR    /    R09       •       ngspice 42       •       Modelo com controles substitutos. Valores simulados.',fontsize=10,color=soft)
    axes=[fig.add_axes([.08,.666-.273*i,.87,.184]) for i in range(3)]
def ax(i,lab,xlab,series):
    a=axes[i]
    for x,y,s,c in series:a.plot(x,y,label=s,color=c,lw=1.65)
    a.xaxis.set_major_formatter(br);a.yaxis.set_major_formatter(br)
    a.set_title(lab,color=ink,loc='left',size=12,weight='bold',pad=7)
    a.text(1,1.06,xlab,color=soft,transform=a.transAxes,ha='right',fontsize=10)
    a.grid(axis='both',alpha=.29)
    a.margins(x=0,y=.10)
    a.tick_params(length=0,pad=6,color=soft,labelsize=9,labelcolor=soft)
    if series[0][2]:a.legend(framealpha=.93,edgecolor='none',labelcolor=ink,ncol=len(series),fontsize=9,loc='best')
def save(s):
    fig.savefig(BASE/(s+'.png'),dpi=155)
    plt.close(fig)
r=data('ac127');s=data('ac68')
f=data('fly_nominal');k=data('fly_limite')
b=data('elevador');d=data('degrau_nominal')
plan('Da rede ao barramento','Entrada de 127 V eficazes a 60 Hz  •  Consumo de 30 W em corrente contínua')
x=r['t']*1000;ms='Tempo (ms)'
ax(0,'Tensão (V)',ms,[(x,r['rede'],'Entrada',blue),(x,r['bus'],'Barramento',orange)])
ax(1,'Corrente na saída da ponte (A)',ms,[(x,r['vponte'],'',teal)])
ax(2,'Tensão no reservatório (V)',ms,[(x,r['bus'],'101 µF',teal),(x,s['bus'],'68 µF',purple)])
save('entrada')
plan('Transferência pelo transformador','Três períodos a 65 kHz  •  Entrada de 127 V  •  Modelos de D6 e XQ1 aproximados')
x=f['t']*1e6;us='Tempo (µs)'
for a in axes:
    a.fill_between(x,0,1,where=f['gate']>.5,transform=a.get_xaxis_transform(),color='#ffebcc',lw=0,zorder=-1)
ax(0,'Correntes (A)',us,[(x,f['lmag'],'Magnetização',orange),(x,f['vsec'],'Enrolamento secundário',teal)])
ax(1,'Tensão do fio preto em relação a SEC (V)',us,[(x,f['ret-sw'],'Faixa clara = XQ1 ligado',blue)])
ax(2,'Tensão de dreno em relação a HOT (V)',us,[(x,k['dreno'],'25 µH',purple),(x,f['dreno'],'3,34 µH',orange)])
save('transformador')
plan('O elevador e a resposta a uma carga adicional','Indutância de 120 µH e comando a 250 kHz adotados no modelo  •  Entrada de 127 V')
x=b['t']*1e6
ax(0,'Comandos das chaves',us,[(x,b['lo']+1.64,'',teal),(x,b['hi'],'',purple)])
axes[0].set_yticks([0,1,1.64,2.64],['0','PQ16 • 1','0','PQ17 • 1'])
axes[0].fill_between(x,1.64,1.64+b['lo'],color=teal,alpha=.1)
axes[0].fill_between(x,0,b['hi'],color=purple,alpha=.1)
ax(1,'Corrente em XL2 (A)',us,[(x,b['lxl2'],'',blue)])
x=d['t']*1000
ax(2,'Tensão na saída elevada (V)',ms,[(x,d['out54'],'',orange)])
axes[2].axvline(1.5,color=soft,ls='--',lw=1)
axes[2].text(3.25,53.13,'Carga de 270 Ω em paralelo a partir de 1,5 ms',color=ink,size=10)
save('elevador')
