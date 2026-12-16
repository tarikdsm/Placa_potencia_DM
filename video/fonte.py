"""Filme didático em oito cenas para Manim CE 0.18.1. Não transforma as fotografias."""
from manim import *
from pathlib import Path
import json
import wave

BASE = Path(__file__).resolve().parent
PROJ = BASE.parent
SCR = BASE / "temporarios"
FALAS = json.loads((BASE / "falas.json").read_text(encoding="utf-8"))
DADOS = json.loads((PROJ / "simulacoes/curvas.json").read_text(encoding="utf-8"))
BG, PAINEL, LINHA = "#071829", "#102A40", "#27435C"
BRANCO, AZUL, GELO = "#F4F9FD", "#78BDFB", "#A5C0D7"
OURO, VERDE = "#FFBE53", "#49E1C1"
FPS = 24

def pos(x,y):
    return np.array([x,y,0])

def txt(s, x, y, size, color=BRANCO, width=13, bold=False, center=False):
    t = Text(s, font="Segoe UI", font_size=size, weight=BOLD if bold else NORMAL,
             color=color, disable_ligatures=True)
    if t.width>width:
        t.scale_to_fit_width(width)
    t.move_to(pos(x if center else x+t.width/2, y))
    return t

def panel(x, y, w, h, col=PAINEL):
    return RoundedRectangle(corner_radius=.13, width=w, height=h, stroke_width=0,
                            fill_color=col, fill_opacity=1).move_to(pos(x,y))

def foto(n, x, y, h):
    f = ImageMobject(str(PROJ / "fotos/originais" / f"{n:02d}.jpg"))
    f.height = h
    return f.move_to(pos(x,y))

def stamp(t):
    sec,ms=divmod(round(t*1000),1000)
    return f"00:{sec//60:02d}:{sec%60:02d},{ms:03d}"

def narration():
    SCR.mkdir(exist_ok=True)
    tempos,sub=[],[]
    with wave.open(str(SCR / "voz.wav"),"wb") as out:
        for i,(_,s) in enumerate(FALAS):
            with wave.open(str(SCR / f"fala-{i}.wav"),"rb") as part:
                if i==0:
                    out.setparams(part.getparams())
                assert part.getparams()[:3]==out.getparams()[:3]
                freq=part.getframerate()
                def silencio(t):
                    out.writeframes(bytes(round(t*freq)*part.getsampwidth()*part.getnchannels()))
                dur=part.getnframes()/freq
                n=np.ceil(dur+1.35)
                ini=sum(tempos)+.5
                silencio(.5)
                out.writeframes(part.readframes(part.getnframes()))
                silencio(n-dur-.5)
                frases=s.replace("flái béque","flyback").strip(".").split(". ")
                peso=sum(len(f) for f in frases)
                for f in frases:
                    fim=ini+dur*len(f)/peso
                    sub.append(f"{len(sub)+1}\n{stamp(ini)} --> {stamp(fim)}\n{f}.\n")
                    ini=fim
                tempos.append(float(n))
    (BASE / "Fonte_UDR.srt").write_text("\n".join(sub), encoding="utf-8")
    print("Durações", tempos, sum(tempos))
    return tempos

class Fonte(Scene):
    def topo(self,i,leg):
        self.add(txt("UNIFI   /   DREAM ROUTER      •      11-03259-07", -6.52,3.49,16,GELO,bold=True))
        self.add(txt(f"0{i+1}   /   08",5.42,3.49,16,VERDE,bold=True))
        self.add(txt(FALAS[i][0],-6.55,2.75,38,bold=True))
        for j in range(8):
            x=-6.5+1.64*j
            self.add(Line(pos(x,-3.18),pos(x+1.50,-3.18),stroke_width=4,color=VERDE if j<=i else LINHA))
        self.add(txt(leg,-6.5,-3.59,16,GELO,width=12.8))
    def marcar(self,pic,x,y,r,col):
        c=pic.get_corner(UL)+RIGHT*pic.width*x/1280+DOWN*pic.height*y/960
        ring=VGroup(Circle(radius=r,color=BG,stroke_width=10),Circle(radius=r,color=col,stroke_width=5)).move_to(c)
        self.play(FadeIn(ring,scale=1.4),run_time=.5)
        return ring
    def prancha(self,i,n,items):
        self.topo(i, "Levantamento fotográfico   /   As funções indicadas dependem das ligações internas." if i else "Placa aberta   /   Mantenha fora da tomada. Os capacitores podem conservar carga perigosa.")
        pic=foto(n,-3.12,-.29,5.08)
        self.add(pic)
        active=None
        for ini,x,y,r,a,b,col in items:
            self.ate(ini)
            if active is not None:
                self.remove(active)
            active=self.marcar(pic,x,y,r,col)
            k=items.index((ini,x,y,r,a,b,col))
            delta=5.05/len(items)
            top=2.21-k*delta
            label=VGroup(panel(3.55,top-delta/2+.04,5.82,delta-.11),
                 txt(a,.97,top-delta*.33,25,col,5.2,True),
                 txt(b,.97,top-delta*.70,18,BRANCO,5.2))
            self.play(FadeIn(label,shift=.14*UP),run_time=.5)
    def grafico(self,boost=False):
        self.topo(5 if boost else 2,
            "LTspice   /   Modelo síncrono em malha aberta. Janela de 16 µs após a pré-carga." if boost else
            "LTspice   /   Exemplo com ponte, capacitor de 68 µF e carga de 1 kΩ. Janela de 150 a 200 ms.")
        self.add(panel(-2.13,-.28,8.83,5.05))
        if boost:
            u,v="V(pwm)","I(Lmag)"
            a,b="Comando da chave  •  0 ou 1","Corrente  •  A"
            d=DADOS["boost"]
            ticks=[0,.25,.5,.75,1]
            eixo=[0,4,8,12,16]
            info=[("PU1   /   LM5121","Hipótese de 22 V para 54 V"),("250 kHz","Frequência escolhida"),("53,64 V","Média simulada em 180 Ω")]
        else:
            u,v="V(entrada)","V(bus)"
            a,b="Rede  •  V","Barramento  •  V"
            d=DADOS["rede"]
            ticks=[-150,-75,0,75,150]
            eixo=[0,12.5,25,37.5,50]
            info=[("110 V eficazes","Rede senoidal de 60 Hz"),("153,52 V","Pico no capacitor"),("14,92 V","Ondulação de pico a pico")]
        self.add(txt(a,-6.20,1.79,17,OURO,bold=True),txt(b,-1.44,1.79,17,VERDE,bold=True))
        xl,xr=-5.25,1.77
        def y(v):
            return -2.04+3.26*((v+.035)/1.07 if boost else (v+180)/360)
        for t,xlab in zip(ticks,eixo):
            x=xl+(xr-xl)*eixo.index(xlab)/4
            self.add(Line(pos(xl,y(t)),pos(xr,y(t)),color=LINHA,stroke_width=2),
                     Line(pos(x,-2.04),pos(x,1.22),color=LINHA,stroke_width=1),
                     txt(str(t).replace(".",","),-5.83,y(t),15,GELO,center=True),
                     txt(str(xlab).replace(".",","),x,-2.33,15,GELO,center=True))
        self.add(txt("Tempo decorrido (µs)" if boost else "Tempo decorrido (ms)",-1.7,-2.68,15,GELO,center=True))
        def curva(arr,color):
            points=[pos(x,y(val)) for x,val in zip(np.linspace(xl,xr,len(arr)),arr)]
            return VMobject(stroke_width=4,stroke_color=color).set_points_as_corners(points)
        def dado(k):
            a,b=info[k]
            cy=1.44-1.73*k
            return VGroup(panel(4.6,cy,3.86,1.55),txt(a,2.95,cy+.28,25,VERDE if k else BRANCO,3.3,True),txt(b,2.95,cy-.32,17,GELO,3.3))
        self.add(dado(0))
        self.play(Create(curva(d[u],OURO),rate_func=linear),run_time=4)
        self.play(FadeIn(dado(1)),run_time=.5)
        self.play(Create(curva(d[v],VERDE),rate_func=linear),run_time=6)
        self.play(FadeIn(dado(2)),run_time=.5)
        cursor=Line(pos(xl,-2.04),pos(xl,1.22),stroke_width=2,color=BRANCO)
        self.play(cursor.animate.shift((xr-xl)*RIGHT),rate_func=linear,run_time=4 if boost else 3)
    def ciclos(self):
        self.topo(3,"Hipótese flyback   /   Representação funcional. Enrolamentos, frequência e relação de espiras desconhecidos.")
        for x,label,col in [(-4.70,"Primário",OURO),(0,"T1",BRANCO),(4.7,"Secundário",VERDE)]:
            self.add(panel(x,.76,3.43,1.86),txt(label,x,1.26,23,col,bold=True,center=True))
        self.add(txt("Chave e controlador",-4.7,.50,17,GELO,center=True),
                 txt("Diodo e capacitor",4.7,.50,17,GELO,center=True))
        for side in (-1,1):
            for j in range(4):
                self.add(Arc(.15,start_angle=0 if side<0 else PI,angle=PI,
                            arc_center=pos(side*.55+(j-1.5)*.3,.52),color=OURO if side<0 else VERDE,stroke_width=4))
        self.add(Line(pos(-.06,.22),pos(-.06,.82)),Line(pos(.06,.22),pos(.06,.82)))
        self.add(txt("ENERGIA NO CAMPO MAGNÉTICO",-2.9,-1.42,15,GELO,bold=True))
        barras=VGroup(*[panel(-2.7+.49*j,-1.98,.39,.45,LINHA) for j in range(12)])
        self.add(barras)
        self.ate(3.5)
        for j in range(4):
            on=j%2==0
            col=OURO if on else VERDE
            leg=txt("Chave fechada   /   Armazenamento" if on else "Chave aberta   /   Transferência",0,-.79,24,col,bold=True,center=True)
            seq=Arrow(pos(-3.05 if on else 1.7,.68),pos(-1.7 if on else 3.05,.68),buff=.09,color=col,stroke_width=6)
            self.play(FadeIn(leg),GrowArrow(seq),run_time=.5)
            self.play(LaggedStart(*[p.animate.set_fill(col if on else LINHA,1) for p in (barras if on else reversed(list(barras)))],lag_ratio=.26),run_time=4.25 if j<2 else 1.75)
            self.remove(leg,seq)
    def encerrar(self):
        self.topo(7,"Segurança   /   A simulação não comprova o funcionamento nem a segurança da placa.")
        for n,x,a in [(16,-5.03,"PU1  •  LM5121"),(18,-1.86,"U4  •  uP9307PSAA")]:
            p=foto(n,x,.06,3.89)
            if n==18:
                p.rotate(PI)
            self.add(p,txt(a,x,-2.31,19,VERDE,2.96,True,True))
        for k,(t,a,b) in enumerate([(1,"Saídas identificadas","Falta confirmar a função de cada fio."),(4.5,"Circuito parcial","Faltam ligações ocultas e dados de T1."),(10,"Ensaios virtuais","Os modelos usam valores estimados."),(15,"Mantenha fora da tomada","Pode haver carga mesmo após desligar.")]):
            self.ate(t)
            cy=1.62-1.27*k
            self.play(FadeIn(VGroup(panel(3.33,cy,6.35,1.13),txt(a,.5,cy+.21,22,OURO if k==3 else BRANCO,5.72,True),
                         txt(b,.5,cy-.24,17,GELO,5.72)),shift=.15*UP),run_time=.5)
    def ate(self,t):
        frames=round((t+self.inicio-self.renderer.time)*FPS)
        if frames>0: self.wait(frames/FPS)
    def construct(self):
        self.camera.background_color=BG
        tempos=narration()
        for i,d in enumerate(tempos):
            self.inicio=sum(tempos[:i])
            if i==0:
                self.prancha(0,1,[(.5,828,229,.36,"22 V   /   Eletrônica","Saída indicada junto a J3",VERDE),
                    (3,887,289,.36,"54 V   /   PoE","Energia para as portas de rede",AZUL),
                    (7,254,536,.95,"Placa do Dream Router","Fonte interna com transformador T1",BRANCO)])
            if i==1:
                self.prancha(1,1,[(.5,917,588,.63,"J1   /   Rede elétrica","Entrada de corrente alternada",OURO),
                    (4.5,772,486,.34,"Fusível temporizado","Marcação T2A 250V",OURO),
                    (7,890,480,.42,"MOV1   /   Varistor","Limita surtos de tensão",OURO),
                    (10.5,755,786,.72,"Filtro de entrada","Bobina e capacitores",OURO)])
            if i==2:self.grafico()
            if i==3:self.ciclos()
            if i==4:
                self.prancha(4,1,[(.5,252,553,.92,"T1   /   Transformador","O secundário recebe pulsos.",VERDE),
                    (5,257,292,.70,"2 × 330 µF   /   35 V","Os capacitores suavizam os pulsos.",VERDE),
                    (10,828,229,.4,"J3   /   22 V","Destino provável dessa filtragem",VERDE)])
            if i==5:self.grafico(True)
            if i==6:
                self.prancha(6,2,[(.5,175,441,.34,"U8   /   Acoplador óptico","Componente de quatro terminais",AZUL),
                    (5,182,525,.25,"U7   /   Lado da saída","Possível referência de tensão",VERDE),
                    (9,177,278,.31,"U4   /   uP9307PSAA","Provável controle de pulsos",OURO)])
            if i==7:self.encerrar()
            self.ate(d)
            self.clear()
