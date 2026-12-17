"""Corpos, enrolamentos e cabos. As dimensões ocultas são aproximações."""
from placa3d import *

def pernas(s,d,z,metal='estanho',radius=None):
    for p in d['pads']:
        x,y=local(d,p)
        r=radius or p['drill']*.36
        s.cyl(r,z+.5,metal,x,y,-.45,n=14)

def eletrolitico(s,d):
    r=d['ref'];h=d['z'];a=d['w']*.46
    alum=d['pkg']=='alu'
    if alum:
        s.box(d['w'],d['h'],1.02,'grafite',b=.16,r=1.18)
        for p in d['pads']:
            x,y=local(d,p)
            s.box(p['w']*.77,p['h']*.81,.33,'estanho',x,y,.1,.12)
        s.turn([(a-.27,1.15),(a,1.36),(a,1.71),(a-.146,1.93),(a-.146,2.22),
                (a,2.49),(a,h-.42),(a-.09,h-.21),(a-.27,h-.08),(a-.47,h-.05)],'aluminio',n=54)
        s.cyl(a-.33,.076,'tampa',b=h-.07,n=54)
        k=1 if r in ('PC58','PC64') else -1
        rot=90 if r=='PC5' else 0
        # Faixa do terminal negativo, orientada segundo a foto superior.
        s.place([0,0,0],[0,0,rot])
        sector=Point(0,0).buffer(a-.23,quad_segs=22).intersection(rectangle(-a,min(.56*k*a,a*k),a,max(.56*k*a,a*k)))
        s.put(geometry(sector,h+.015),'azul')
        cap,vn=d['val'].split()
        s.place([0,0,0],[0,0,0 if r=='PC5' else 90 if k<0 else -90])
        for j,t in enumerate(['CapXon',cap[:-1],vn,'PD115' if k<0 else 'PM223' if r=='PC58' else 'PM225']):
            s.label(t,-.135*a,(1.5-j)*.383*a,h+.036,1.12*a if j in (0,3) else .78*a,.285*a,'tinta',font='Sans-Regular')
        s.place([0,0,0])
    else:
        pernas(s,d,.86)
        a=d['w']*.5
        s.cyl(a*.92,1.1,'borracha',b=.61)
        s.turn([(a-.27,.8),(a-.04,1.1),(a,1.28),(a,1.83),(a-.33,2.27),
                (a-.33,2.68),(a,3.1),(a,h-.39),(a-.13,h-.15),(a-.28,h),
                (a-.52,h),(a-.67,h-.1),(a*.86,h-.14)],'preto',n=72,fill=False)
        s.cyl(a*.90,.15,'aluminio',b=h-.27,n=72)
        for angle in (14,104):
            s.box(a*1.7,.096,.028,'ferrite',b=h-.109,r=.026,ang=(0,0,angle),n=2)
        polar={'XC1':pi/2,'XC2':-3*pi/4,'XC6':-pi/2}[r]
        section=np.linspace(-.285,.285,14)+polar
        vr=np.array([[[(a+.012)*cos(u),(a+.012)*sin(u),z] for u in section] for z in [3.11,h-.3]])
        v=vr.reshape(-1,3)
        faces=np.array([[j,j+1,j+15] for j in range(13)]+[[j+15,j+14,j] for j in range(13)])
        s.put((v,faces,normals(v,faces)),'aco')
        for z in np.arange(4,h-1,3.5):
            s.label('−',0,0,z,.34*a,.32,'grafite',[90,0,polar*180/pi+90],wrap=a+.035)
        if r!='XC6':
            for ang in ((0,-84,72) if r=='XC1' else (0,94,-163)):
                for lab,yy in [('CapXon',h*.73),(d['val'].split()[0][:-1]+'µF',h*.53),('400V',h*.33)]:
                    s.label(lab,0,0,yy,a*1.08,a*.26,'seda',[90,0,ang],wrap=a+.044)
        else:
            s.label('105°C',0,0,7,4.2,.91,'seda',[90,0,0],wrap=a+.034)

def atq(s,d):
    r='T1';h=d['z']
    s.obj(r,'base')
    s.box(24.5,26.34,1.22,'preto',b=.51,r=1.6)
    for p in d['pads'][:4]:
        x,y=local(d,p)
        s.box(2.95,2.6,3.37,'grafite',x,y+1.12,.17,.21)
        s.cyl(.38,3.31,'estanho',x,y,-.64,n=18)
        for turn in (1.21,1.75):
            s.turn([(.42,0),(.57,.08),(.57,.3),(.42,.39)],'cobre2',x,y,turn,n=16)
    # Pino 4 encurtado, elo físico entre as duas partes do primário.
    s.box(2.95,2.6,3.37,'grafite',3.59,-12.15,.17,.21)
    s.cyl(.38,2.78,'estanho',3.59,-13.27,.11,n=18)
    for turn in (1.21,1.75):
        s.turn([(.42,0),(.57,.08),(.57,.3),(.42,.39)],'cobre2',3.59,-13.27,turn,n=16)
    s.obj(r,'ferrite_inferior')
    s.box(26.74,24.8,2.19,'ferrite',b=1.16,r=1.5,bevel=.21)
    s.cyl(5.5,10.84,'ferrite',b=3.31,n=64)
    s.obj(r,'carretel')
    for b in [3.25,13.52]:
        s.cyl(10.39,.45,'grafite',b=b,n=60)
    s.turn([(5.55,3.5),(5.72,3.5),(5.72,13.73),(5.55,13.73)],'grafite',fill=False)
    # N1, N3 e N2 têm dois fios em paralelo. As voltas compartilham o mesmo eixo.
    # O afastamento é ilustrativo. A folha possui uma única saída.
    # Diâmetros nominais de fio segundo a tabela 5 da Semitel (p. 3).
    pernas_x={'1':-6.91,'2':-3.41,'3':.09,'4':3.59,'5':7.09,'A':.79,'B':-1.23}
    for name,n,rho,rad,nf,lo,hi,de,ate in [
            ('N1',16,5.995,.20,2,3.94,13.23,'3','4'),
            ('N2',4,7.13,.30,2,4.92,11.82,'A','B'),
            ('N3',15,7.91,.20,2,3.94,13.23,'4','5'),
            ('N4',3,8.83,.15,1,6.68,10.64,'2','1')]:
        s.obj('T1',name)
        for k in range(nf):
            sec=name=='N2'
            a=np.linspace(0,n*2*pi,1+52*n)+(pi if sec else 0.)
            z=lo+(k*.64 if sec else 0.)+np.linspace(0,hi-lo,len(a))
            raio=rho+(0. if sec else .421*k)
            v=np.column_stack([raio*np.sin(a),-raio*np.cos(a),z])
            s.tube(v,rad,name,sides=10)
            # Saídas esquemáticas do carretel. O curso real sob a fita é desconhecido.
            for pt,final,end in [(v[0],de,False),(v[-1],ate,True)]:
                x=pernas_x[final]+(k-.5)*rad*2.03
                side=1 if sec else -1
                z=pt[2]
                if sec:
                    caminho=[pt,(x*.75,9.43,z),(x,11.31,z+.15),(x,11.95,11.63)]
                else:
                    outer=13.46 if end else 3.68
                    caminho=[pt,(x*.41,-9.32,outer),(x,-11.05,outer),(x,-12.05,4.03),(x,-13.27,1.89)]
                s.tube(caminho,rad,name,sides=9)
    s.obj('T1','folha')
    # Uma faixa de 6 mm, bordas isoladas entre si. O pequeno vão explicita a abertura.
    angle=np.linspace(.59,2*pi+.54,120)
    v=np.array([[[(9.2+.16*i)*sin(a),-(9.2+.16*i)*cos(a),z] for a in angle] for i,z in [(0,5.7),(1,5.7),(1,11.7),(0,11.7)]])
    a,b,_=v.shape
    ff=walls(a,b)
    ff=ff[~(np.ptp(ff%b,axis=1)>3)]
    vv=v.reshape(-1,3)
    s.put((vv,ff,normals(vv,ff)),'folha')
    s.tube([(5.13,-7.69,6.55),(5.6,-8.61,4.25),(6.7,-8.10,3.44)],.398,'folha',14)
    s.obj('T1','isolamento')
    s.turn([(9.47,3.11),(9.84,3.39),(9.84,13.59),(9.28,13.83)],'fita2',n=80,fill=False)
    s.box(22.24,24.8,.48,'fita',b=13.51,r=2.08)
    for side in (-1,1):
        s.box(21.4,.74,9.87,'fita2',0,side*11.99,3.39,1.12,bevel=.2)
        for k in range(3):
            s.box(21.7,.2,.19,'fita',0,side*12.39,5.4+k*2.65,.08)
        s.obj('T1','ferrite_superior')
        s.box(2.24,21.7,10.98,'ferrite',side*12.04,0,3.34,.54)
        s.obj('T1','isolamento')
    s.obj('T1','ferrite_superior')
    # Abertura por onde emergem os dois cabos no lado secundário.
    s.box(26.78,23.76,2.22,'ferrite',0,-.82,13.95,.88,bevel=.23)
    for side in (-1,1):
        s.box(10.2,2.47,2.22,'ferrite',side*8.28,11.93,13.95,.74,bevel=.19)
    s.box(6.45,1.68,1.19,'grafite',0,10.65,14.58,.26)
    s.obj('T1','faixa')
    s.box(27.33,13.08,.337,'fita',0,0,h-.34,r=.12,bevel=.099)
    for side in (-1,1):
        s.box(.27,13.08,14.97,'fita',side*13.53,0,1.38,.11)
        s.box(.05,.91,14.36,'fita2',side*13.66,-3.35,1.84,.02)
    for a,y,w in [('ATQ27',3.92,13.75),('455',0,8.52),('2223 M',-3.83,14.42)]:
        s.label(a,(w-13.75)*.5,y,h+.012,w,2.68,'laser',font='Sans-Regular')
    s.cyl(.47,.025,'laser',-8.4,-4.75,h+.015,n=24)
    for i,(k,pts,rr,col) in enumerate([
        ('A',[(.79,11.98,11.05),(.99,12.1,16.5),(.62,14.84,19.33),(-1.1,17.42,16.8),(-1.91,18.26,9.52)],.82,'fio_branco'),
        ('B',[(-1.23,12.15,11.05),(-1.24,12.2,17.14),(-.23,15.44,20.76),(5.84,17.58,18.32),(9.26,18.01,9.81)],.85,'fio_preto'),
        ('C',[(6.7,-8.1,3.44),(7.95,-12.36,4.6),(10.78,-14.71,4.68),(13.95,-17.63,3.51)],.54,'fio_amarelo')]):
        s.obj('T1',FIO[k])
        p=PADS['T1.'+k]
        x,y=local(d,p)
        s.tube(pts+[(x,y,1.2),(x,y,-.64)],rr,col,56,14)

def xl1(s,d):
    h=d['z']
    pernas(s,d,3.1)
    s.box(17.92,19.5,1.77,'preto',b=.32,r=1.22)
    for q in [-1,1]:
        s.box(17.98,2.22,18.19,'grafite',0,8.86*q,.77,.6,bevel=.23)
        s.box(18.12,3.2,1.23,'preto',0,8.58*q,18.31,.56)
        s.box(1.24,14.8,16.62,'ferrite',q*8.56,0,2.28,.3)
    s.cyl(4.43,17.4,'ferrite',0,8.77,10.46,[90,0,0])
    for i in range(2):
        for k,mat in [(0,'enrolamento'),(1,'cobre')]:
            a=np.linspace(0,16*pi,300)
            u=np.linspace(-7.49,-.67,len(a))+i*7.8+k*.46
            p=np.column_stack([7.18*np.cos(a),u,10.61+7.18*np.sin(a)])
            s.tube(p,.216 if k==1 else .256,mat,sides=8)
    s.box(15.4,.69,16.91,'plastico',b=1.81,r=.21)
    s.box(8.65,20.09,.56,'fita2',3.45,0,19.25,.24)
    for q in [-1,1]:
        s.box(8.66,.45,18.37,'fita',3.45,q*9.9,1.18,.22)
    s.box(1.29,15,1.37,'grafite',-7.74,0,17.92,.24)
    s.box(1.15,14.67,.17,'fita',4.04,0,19.83,.04)

def semicondutor(s,d):
    t=d['pkg'];r=d['ref'];w,h,z=d['w'],d['h'],d['z']
    if t in ('bridge','to262','fuse'):
        if t=='bridge':
            for p in d['pads']:
                x,y=local(d,p)
                s.box(.51,.89,3.9,'estanho',x,y,-.39,.06)
            s.box(w,h,z-3.,'grafite',b=3,r=.49,bevel=.32)
            s.label('+    ~     ~    –',-w/2-.025,0,5.15,h*.87,.83,'laser',[90,0,-90])
            s.label('…406',-w/2-.03,.12,10.25,5.45,.97,'laser',[90,0,-90])
        elif t=='to262':
            # HCI70R600, SemiHow p. 7. Face da marcação voltada a XC6 em M13 e M14.
            # Altura soldada estimada, com as pernas encurtadas. Sem furo na aba.
            base=z-8.65-1.26
            for p in d['pads']:
                x,y=local(d,p)
                s.box(.813,.42,base-3.78+.59,'estanho',x,y,-.53,.038)
                s.box(1.27,.42,3.92,'estanho',x,y,base-3.78,.06)
            s.box(w,1.27,9.77,'aluminio',0,2.69-1.27/2,base+.14,.14)
            s.box(w,3.59,8.65,'grafite',0,-.215,base,.26,bevel=.28)
            s.cyl(.72,.045,'preto',2.49,-2.002,base+2.14,[90,0,0],n=28)
            s.label('…24Wg',-.67,-2.038,base+5.85,4,.81,'laser',[90,0,0],font='Mono-Regular')
            s.label('…CI70R600',0,-2.038,base+4.48,7.79,1.06,'laser',[90,0,0],font='Mono-Regular')
        else:
            pernas(s,d,1.3)
            s.box(w,h,z-.85,'grafite',b=.88,r=1.05,bevel=.47)
            for i,(mark,wd) in enumerate([('392',3.65),('T2A 250V',6.46)]):
                s.label(mark,0,-h/2-.025,6.53-1.72*i,wd,.94,'seda',[90,0,0],font='Sans-Regular')
        return
    if t=='dual':
        for p in d['pads']:
            x,y=local(d,p)
            s.box(.92 if p['num']!='3' else 3.55,1.45,.39,'estanho',x,y,.11,.065)
        s.box(w,h,z-.28,'grafite',b=.28,r=.19)
        s.label('10T100',0,-.27,z+.017,3.27,.81,'laser',font='Mono-Regular')
        s.box(3.39,.19,.04,'laser',0,-2.18,z)
        return
    if t=='fet':
        for i,p in enumerate(d['pads']):
            x,y=local(d,p)
            a,b=(.4,.69) if r=='PQ17' else (.69,.4)
            s.box(a,b,.27,'estanho',x,y,.11,.04)
        aba=d['aba']
        x,y=local(d,aba)
        s.box(aba['w'],aba['h'],.25,'estanho',x,y,.11,.045)
        s.box(w-.12,h-.12,z-.24,'grafite',b=.24,r=.13)
        # Com a inscrição na posição de leitura, o ponto 1 fica embaixo à esquerda.
        rot={'PQ9':90,'PQ16':-90,'PQ17':180}[r]
        s.place((0,0,0),(0,0,rot))
        s.cyl(.41,.018,'preto',0,1.98,z,n=24)
        for i,txt in enumerate([*d['val'].split(),{'PQ9':'1L01','PQ17':'1G01','PQ16':''}[r]]):
            s.label(txt,0,.76-1.02*i,z+.013,2.63,.63,'laser',font='Mono-Regular')
        s.place((0,0,0))
        x,y=local(d,d['pads'][0])
        s.cyl(.165,.034,'laser',x*.82,y*.86,z,n=19)
        return
    for p in d['pads']:
        x,y=local(d,p)
        if p['num']=='21':
            s.box(p['w'],p['h'],.2,'estanho',x,y,.1)
            continue
        horiz=t in ['tssop','so8']
        sign=1 if (x if horiz else y)>0 else -1
        out=abs(x) if horiz else abs(y)
        side=.5*(w if horiz else h)
        c=y if horiz else x
        axis=lambda u,z: (sign*u,c,z) if horiz else (c,sign*u,z)
        points=[axis(side-.25,z*.49),axis(side+.09,z*.49),axis(side+.26,z*.41),
                axis(out-.19,.263),axis(out+.05,.21),axis(out+.39,.21)]
        width=.223 if t=='opto' else .128 if t in ('sot23','so10') else .094
        s.tube(points,width,'aluminio',smooth=12,sides=6)
        s.box(p['w']*.81,p['h']*.72,.12,'solda',x,y,.11,.06,n=2)
    s.box(w,h,z-.235,'grafite',b=.235,r=.169,bevel=.086)
    x,y=local(d,d['pads'][0])
    s.cyl(.156,.021,'preto',np.sign(x)*(w/2-.4),np.sign(y)*(h/2-.4),z,n=14,bevel=.006)
    data={'PU1':(['LM5121','MH'],90,3.53,.82),'U4':(['uP9307PSAA','DFCG000.01','2210'],0,4.04,.57),
          'U7':(['T4A3'],0,2.09,.52),'U8':(['M19','1008 • X'],90,4.98,.94)}
    texts,rot,width,size=data[r]
    s.place((0,0,0),(0,0,rot))
    for i,txt in enumerate(texts):
        s.label(txt,0,((len(texts)-1)*.5-i)*size*1.49,z+.011,width,size,'laser',font='Mono-Regular')
    s.place((0,0,0))

def discreto(s,d):
    r=d['ref'];t=d['pkg'];w,h,z=d['w'],d['h'],d['z']
    if t in ('disc','ycap'):
        for p in d['pads']:
            x,y=local(d,p)
            s.tube([(x,y,-.41),(x,y,1.42),(x*.89,y*.91,z*.33),(x*.63,y*.72,z*.61)],.31,'estanho',18)
        s.place((0,0,0),(0,0,-55 if t=='ycap' else -12))
        s.turn([(w*.38,0),(w*.45,h*.036),(w*.475,.38),(w*.5,h*.39),
                (w*.5,h*.61),(w*.477,h-.43),(w*.42,h)],'epoxi' if t=='ycap' else 'ocre',0,h*.5,z-w*.50,[90,0,0],n=56)
        if r=='MOV1':
            # Foto 11, inscrição lida olhando do lado do transformador para a entrada.
            s.label('TVR',0,h*.5+.02,7.92,3.57,1.13,'laser',[90,0,180])
            s.label('10511',0,h*.5+.02,6.15,5.45,1.09,'laser',[90,0,180])
        return
    if t=='film':
        pernas(s,d,1.3)
        s.box(w,h,z-.75,'cinza',b=.74,r=.57,bevel=.36)
        s.box(w*.87,h*.946,.18,'plastico',b=.73,r=.25)
        # Lados de inscrição propostos. As fotos mostram apenas recortes da impressão.
        lado=1 if r=='C23' else -1
        textos=('0.33 µF','MPX2    40/110/56','250V~   275V~','P7') if r=='C23' else (
            '0.1 µF    K','40/110/56B  X2','275V~   305V~')
        for j,txt in enumerate(textos):
            s.label(txt,lado*(w/2+.02),0,z*(.76-.14*j),h*.78,z*.082,'tinta',
                    [90,0,lado*90],font='Sans-Regular')
        return
    if t in ('l','cm','block'):
        for p in d['pads']:
            x,y=local(d,p)
            s.box(p['w']*.84,p['h']*.85,.49,'estanho',x,y,.1,.12)
        s.box(w,h,z-.43,'121' if t!='cm' else 'bobina',b=.43,r=min(.91,w*.14),bevel=.32)
        if t=='block':
            s.label('121',0,0,z+.019,6.45,4.21,'ferrite',font='Sans-Regular')
        elif t=='l':
            s.label('1R0',0,0,z+.016,2.82,1.41,'ferrite',ang=(0,0,0 if r=='L7' else 90),font='Sans-Regular')
        else:
            s.box(w*.67,.36,.019,'grafite',0,h*.32,z,r=.07)
        return
    if t=='r45':
        s.place((0,0,0),(0,0,45))
    if t=='d':
        s.box(w,h,z-.22,'grafite',b=.22,r=.13,bevel=.099)
        p=d['pads'][1]
        x,y=local(d,p)
        if r!='D11':
            s.box(.18 if w>h else w*.93,h*.91 if w>h else .18,.018,'laser',x*.77,y*.77,z,.036,n=2)
        for p in d['pads']:
            x,y=local(d,p)
            s.box(p['w']*.78,p['h']*.83,.28,'estanho',x,y,.1,.072)
        if r in ['PD14','PD15']:return
        lab={'PD108':'F09','PD16':'CA','D10':'G15M'}.get(r,d['val'])
        s.label(lab,0,0,z+.014,max(w,h)*.57,min(w,h)*.34,'laser' if r!='D10' else 'bobina',
                ang=(0,0,0 if w>h else 90),font='Mono-Regular')
        return
    flip=w<h
    col='ceramica' if t=='c' else 'grafite'
    size=.17 if min(w,h)<.9 else .22
    s.box(w,h,z-.023,col,b=.123,r=.058,bevel=.026,n=3)
    for i in (-1,1):
        u,v=(w+.034,h*size) if flip else (w*size,h+.034)
        dx,dy=(0,i*(h-v)*.5) if flip else (i*(w-u)*.5,0)
        s.box(u,v,z+.052,'estanho',dx,dy,.092,.043,bevel=.033,n=3)
    if r in ('PR22','PR78','R4','R1','R20','R72','R73','R37','R38'):
        lab={'R4':'2002','R1':'R30','R20':'R470','R72':'105','R73':'105','R37':'2613','R38':'2613'}.get(r,'R060')
        s.label(lab,0,0,z+.128,max(w,h)*.53,min(w,h)*.56,'seda',ang=(0,0,90 if flip else 0),font='Mono-Bold')
    s.place([0,0,0])

def conectores(s,d):
    r=d['ref']
    if r=='J1':
        for p in d['pads']:
            x,y=local(d,p)
            s.tube([(x,y,-.45),(x,y,3.8),(x+.72,y,5.12),(0,y,5.62)],.57,'estanho',24)
        s.box(16.16,12.15,10.6,'plastico',3.83,0,1.01,.65,bevel=.4)
        s.box(4.9,12.22,10.76,'cinza',9.69,0,.96,.42)
        s.box(4.09,12.32,.79,'plastico',3.12,0,11.2,.24)
        for side,col in [(-1,'fio_branco'),(1,'fio_preto')]:
            s.cyl(2.32,.41,'cinza',12.06,side*3.4,6.4,[0,90,0],n=26)
            s.obj('J1','chicote')
            path=[(12.17,side*3.4,6.4),(18.86,3.4*side,6.6),(24.8,2+side*3.17,7.15),
                  (30.8,9+side*2.2,7.18),(39.8,15.5+side*2.05,9.24),(48.85,16.71+side*2,10.11)]
            s.tube(path,1.46,col,48,16)
            s.obj('J1')
        return
    angle=-34 if r=='J3' else 0
    s.place((0,0,0),(0,0,angle))
    for i in range(4):
        x=(i-1.5)*1.27
        s.box(.42,.42,3.71,'aluminio',x,0,-.5,.056)
    s.box(6.93,4.28,3.29,'plastico',b=.13,r=.36)
    s.box(6.51,3.98,3.5,'papel',b=3.33,r=.31)
    s.box(3.65,.46,1.57,'cinza',0,-2.14,4.57,.17)
    s.box(3.64,.45,.31,'plastico',0,-2.47,5.91,.14)
    cols=['fio_vermelho','fio_branco','fio_verde','fio_preto']
    if r=='XJ2':cols.reverse()
    # A extensão dos cabos foi encurtada no modelo.
    for i,col in enumerate(cols):
        x=(i-1.5)*1.27
        s.box(1.13,1.58,.12,'ferrite',x,0,6.75,.11)
        s.group='chicote'
        if r=='XJ2':
            path=[(x,0,6.77),(x,0,10.56),(x+.95,2.51,13.03),(x+5.18,7.44,13.01),(9.87+x*.62,11.77,12.98)]
        else:
            path=[(x,0,6.77),(x,0,10.3),(x,3.37,12.63),(x-.83,6.55,12.5),(-2.48+x*.63,11.23,12.09)]
        s.tube(path,.53,col,32,12)
        s.group=''
    s.group='chicote'
    if r=='J3':p=[(-1.85,9.42,12.42),(-2.54,13.04,12.59),(1.55,18.53,12.42),(8.9,23.85,11.48),(19.33,29.42,10.25)]
    else:p=[(8.21,10.45,13.0),(14.53,13.84,12.50),(22.22,13.22,11.02),(30.81,12.8,10.25)]
    points=spline(p,62)
    s.tube(points,1.99,'malha',sides=16)
    for i in range(3):
        fr=spline(p,121)
        t=np.linspace(0,2*pi*13,len(fr))+i*2.094
        tangent=unit(np.gradient(fr,axis=0))
        v=unit(np.cross(tangent,[0.,0.,1.]))
        w=np.cross(tangent,v)
        s.tube(fr+1.985*(v*np.cos(t[:,None])+w*np.sin(t[:,None])),.064,'borracha',sides=4)
    s.obj(r)

def fixacao(b):
    for j,(path,size) in enumerate([
        ([(6.55,11.53,2),(8.51,15.24,2.49),(15.41,15.68,1.59),(22.1,15.45,2.8),(28.7,14,2.12),(29.4,8.8,1.9)],1.9),
        ([(11.4,14.96,2.1),(14.32,16.11,2.8),(20.13,17.3,2.58),(27.81,15.9,2.73)],1.53),
        ([(33.92,28.27,2),(36.61,29.75,3),(37.3,35.47,3.57),(36.4,42.6,3.2),(35.56,47.6,3.55)],2.45),
        ([(54,36.66,2.17),(56.48,38.39,2.87),(56.67,46.1,3.32),(57.36,51.92,2.78)],2.1),
        ([(45.9,16.58,1.8),(47.97,21,2.66),(54.55,21.47,1.7),(58.98,20.33,1.96),(60.21,16.26,1.47)],1.8),
        ([(60.13,47.45,2.4),(65.84,49.85,3.9),(73.92,50.6,3.5),(77.54,52.67,2.8),(78.25,64.68,3.2)],2.52),
        ([(57.98,71.05,1.71),(65.1,71.45,2.57),(72.41,71.52,1.95),(78.28,70.13,3.3)],1.84),
        ([(19.6,61.6,1.8),(22.46,63.3,2.7),(22.56,67.41,1.8),(20.7,69.18,2.3)],1.81),
        ([(64.34,32.18,2.19),(68.74,30.47,2.7),(76.1,30.25,2.14),(83.51,30.02,1.9)],1.84)
        ]):
        b.obj('Fixacao','cola_'+str(j))
        points=spline([[*pos(x,y),z] for x,y,z in path],39)
        radius=size*(.94+.085*np.sin(np.linspace(.2,8,39)))
        radius[:4]*=[.48,.75,.91,.98];radius[-4:]*=[.98,.87,.67,.37]
        b.tube(points,radius,'cola',sides=14)

def construir():
    s=Book()
    plano_placa(s)
    fixacao(s)
    return montar_corpos(s)

def montar_corpos(s):
    """A mesma sequência de primitivas para a malha e os sólidos de intercâmbio."""
    for r,d in PECAS.items():
        if d['status'] not in (1,3):continue
        s.obj(r)
        t=d['pkg']
        if t=='atq':atq(s,d)
        elif t in ('alu','el'):eletrolitico(s,d)
        elif t in ('ac','plug','oblique'):conectores(s,d)
        elif t in ('bridge','to262','fuse','fet','so10','opto','dual','sot23','tssop'):semicondutor(s,d)
        elif t=='choke':xl1(s,d)
        elif t=='resin':
            s.tube([(-5,0,.09),(-4.52,.23,.11),(-3.31,.57,.35),(-1.42,-.21,.67),(0,-.4,.56),(2.32,.12,.41),(3.51,.54,.25),(4.92,.3,.065),(5.46,.11,.02)],[.6,1.83,2.34,2.65,2.68,2.93,2.43,1.28,.57],'resina',sides=23)
            for v,f,n in s.layers['XG1','','resina']: v[:,2]=np.maximum(v[:,2],.07)
        else:discreto(s,d)
    return s
