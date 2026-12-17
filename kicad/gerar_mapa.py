"""Implantação fotográfica. Somente geometria, sem pinos ou cobre elétrico."""
import argparse
import csv
import json
import math
import uuid
from pathlib import Path
from html import escape
from volumes import model, overlay

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--largura', type=float, default=100)
parser.add_argument('--altura', type=float, default=75)
parser.add_argument('--espessura', type=float, default=1.6)
parser.add_argument('--furos', type=float, nargs=4, help='Diâmetros em mm, frente ES, DS, EI e DI')
p = parser.parse_args()
W, H = p.largura, p.altura
assert min(W, H, p.espessura) > 0
if p.furos and min(p.furos) <= 0:
    parser.error('Digite quatro diâmetros positivos.')
S = W / 90

# Plano de leitura em unidades de desenho, origem no alto à esquerda da frente.
# As coordenadas de entrada são as das fotos exibidas, não da matriz EXIF.
def frente(x, y):
    frac = (y - 222 + .022*(x-120))/679
    return (90*(x-121+4*frac)/(897+37*frac), 67.5*frac*(1+.035*(1-frac)))

def verso(x, y):
    frac = (y - 1126)/1877
    return (90*(1-(x-65+58*frac)/(2454+107*frac)), 67.5*frac*(1+.044*(1-frac)))

# Aproximação do contorno a partir do verso (inclusive corte da entrada e chanfro).
outline = [(0,0),(68,0),(90,14.2),(90,29.2),(86.95,29.2),(86.95,46),
           (90,46),(90,67.5),(0,67.5)]
holes = [(4.6,15.2,3.25),(85.6,20.8,2.55),(4.6,63.1,2.45),(85.3,63.1,3.48)]
if p.furos:
    holes = [(x,y,d/S) for (x,y,_),d in zip(holes,p.furos)]

with (HERE.parent/'fotos/microscopia.csv').open(encoding='utf-8-sig') as arq:
    micros = [(r['id'], r['referencias'].split(',')) for r in csv.DictReader(arq, delimiter=';')]
parts = []
def add(face, ref, x,y,w,h, desc='?', kind='body', phot='', text='', angle=0):
    if ref in 'U4 XG1 D1 D2 D9 D10 R4 R1 R20 R21 R37 R38 C2 C35 C36 C31 C38 C21 R22 R23 R58 R59 R34'.split():
        phot+=',20'
    if ref in 'U4 U8 U9 D9 D10 XG1 XQ1 R34 R20 R21 R37 R38 R1 C2 C38 R23 R22 C21 R61 R63'.split():
        phot+=',21'
    if ref in 'U8 U9 D9 D10 XG1 XQ1 R20 R37 R38 R1 C2 R23 R22 C21 R61 R63 C31 C35 C36 D6 D11 C25 C33 R39 R46 R47 R42 R41 U7 R66 D13 L7 L9 PL2 PC57 PR22 PR78 PC59 PC60 PC61 C34 C39 C40 C41 C42 L6'.split():
        phot+=',22'
    if ref in 'XBR1 PU1 R4 R20 R21 C2 R37 R38 D1 D2 D6 D11 C25 C31 C33 C35 C36 R61 PL2 PC57 PR22 PR78 PR5 PR6 PC17 PD108 PD16 PC98 PC59 PC60 PC61 PR82 PR27 PC37 PC38 PC18 PD14 PR31 PC97 PR30 PL10 PC7 PC8 PC9 PR32 PD15'.split():
        phot+=',23'
    for codigo, referencias in micros:
        if ref in referencias:
            phot += ',' + codigo
    fn = frente if face == 'F' else verso
    x, y = fn(x,y)
    if face == 'F':
        w,h = w/10.25, h/10.1
    else:
        w,h = w/28, h/28
    parts.append((face,ref,x,y,w,h,desc,kind,phot,text,angle))

def f(*args,**kwargs): add('F',*args,**kwargs)
def b(*args,**kwargs): add('B',*args,**kwargs)

# X indica uma referência fotográfica local, nunca uma designação lida.
f('J1',909,588,188,125,'Entrada CA, dois contatos','conn','1,5,10,12','Entrada CA')
f('XF1',768,485,93,43,'392 / T 2A 250V, fusível temporizado','body','5,6,11','T2A 250V')
f('MOV1',888,482,129,44,'TVR 10511*','disc','5,11','TVR 10511')
f('C23',920,772,102,201,'330 nF, MPX2. Atribuição pelo passo de 15 mm. C23 ou CX3 a rever','body','1,5,12')
f('XC5',680,596,57,131,'100 nF K, X2. Atribuição pelo passo de 10 mm','body','1,5,11')
f('XL1',751,779,184,199,'Choque de entrada provável','coil','1,5,12','Filtro CA')
f('XBR1',623,760,35,167,'Provável ponte retificadora, preta e fina. Quatro terminais e final 406 informados pelo proprietário. GBL406 ou GBU406 a confirmar','body','1,7,12,15','…406')
f('XC1',528,605,208,208,'CapXon 68 µF 400 V','can','1,11,13','68 µF / 400 V')
f('XC2',520,805,149,149,'CapXon 33 µF 400 V, informado pelo proprietário','can','1,3,13','33 µF / 400 V')
f('XC6',272,826,57,57,'Eletrolítico auxiliar provável','can','1,4,12,13')
f('XQ1',271,737,114,43,'Provável HCI70R600, TO-262. Três terminais sob XG1 segundo o proprietário','body','1,4,12,20')
f('T1',274,567,292,285,'ATQ27 / 455 / 2223 M','trafo','1,2,3,4,7,12,20,22','ATQ27')
f('C17',497,427,97,45,'Disco azul, classe a confirmar','disc','1,5,6','',38)
f('XC3',213,311,104,104,'CapXon 330 µF 35 V','can','1,3,12','330 / 35 V')
f('XC4',325,311,104,104,'CapXon 330 µF 35 V','can','1,3,12','330 / 35 V')
f('PC56',429,262,22,81,'Ilha aparentemente livre','empty','3,6')
f('PC58',486,262,65,65,'CapXon 47 µF 35 V','can','3,5,6','47 / 35 V')
f('PC23',572,247,39,20,'Cerâmico sem marcação','body','3,5,6')
f('PQ9',489,340,57,46,'D011 / N10R / 1L01, candidatos MTD011N10RH8 e KWD011N10RH8','chip','3,5,6')
f('XL2',597,336,124,126,'Marcação 121, indutância a confirmar','body','1,3,5,6','121')
f('PQ17',692,304,51,48,'B030 / N10R / 1G01, candidato CYStek MTB030N10RH8','chip','5,6')
f('PQ16',692,358,51,48,'B030 / N10R, candidato CYStek MTB030N10RH8','chip','5,6')
f('PC64',765,290,64,64,'CapXon 18 µF 63 V','can','5,6','18 / 63 V')
f('PC5',870,358,64,64,'CapXon 18 µF 63 V','can','5,6','18 / 63 V')
f('J3',817,257,78,38,'22 V na serigrafia, quatro fios','conn','5,6,12','22 V',34)
f('XJ2',880,307,76,36,'54 V na serigrafia, quatro fios','conn','5,6,12','54 V')

# Verso. As regiões de baixo contraste não permitem deduzir o valor.
b('PU1',1219,1305,110,158,'LM5121 / MH, Texas Instruments, HTSSOP de 20 terminais','chip','7,9,16','LM5121')
b('U4',2351,2593,130,110,'uP9307PSAA / DFCG000.01 / 2210, 10 terminais','chip','7,8,18','uP9307PSAA')
b('U8',2344,2051,99,183,'M19 / 1008 • X, provável optoacoplador Lite-On LTV-1008','chip','7,8,18,19','1008')
b('U7',2291,1796,72,38,'T4A3, provável referência TL432AI, SOT-23 de 3 terminais','chip','7,8,17,18')
b('U9',2102,1851,78,120,'Posição livre','empty','7,8,17,18')
b('D13',2104,1736,83,40,'Posição livre','empty','7,8,17,18')
b('D11',1733,1791,88,172,'DX, diodo de dois terminais com o mesmo emblema de D6. Modelo desconhecido','body','7,8,17,19')
b('D6',1855,1795,93,173,'10T100, provável retificador do secundário','body','7,8,17,19','10T100')
b('D9',2252,2260,91,48,'Marcação A7. Modelo desconhecido','body','7,8,18,19')
b('D10',2039,2247,55,90,'Diodo, inscrição parcial','body','7,8,18,19')
b('D1',1750,2775,99,55,'A7','body','7,8,19')
b('D2',1750,2860,99,54,'Posição livre','empty','7,8,19')
b('R4',1906,2816,108,56,'2002','body','7,8,18,19')
b('R20',1837,2518,102,52,'R470','body','7,8,18,19')
b('R21',1837,2582,102,47,'Posição livre','empty','7,8,18,19')
b('R72',477,2596,58,115,'105','body','7,9')
b('R73',371,2685,114,55,'105','body','7,9','',-45)
b('R1',2342,2277,31,87,'R30, leitura de 0,30 Ω','body','7,8,18,19')
b('R37',1844,2228,52,108,'2613','body','7,8,18,19')
b('R38',1782,2228,52,108,'2613','body','7,8,18,19')
b('PR22',1558,1431,51,108,'R060','body','7,9,15')
b('PR78',1492,1431,51,108,'R060','body','7,9,15')
b('L7',2021,1378,105,97,'1R0','body','7,8','1R0')
b('L9',2015,1214,117,117,'Componente magnético','body','7,8')
b('L6',2190,1206,69,73,'Referência a confirmar','body','7,8')
b('PL2',1690,1277,113,115,'Componente magnético','body','7,9')
b('PL10',805,1542,109,103,'1R0','body','7,9','1R0')
b('PL1',596,1523,91,85,'Componente magnético','body','7,9')
b('PD108',1281,1441,90,46,'Diodo, inscrição F09 aparente','body','7,9,16')
b('PD16',1029,1405,82,40,'Diodo, inscrição CA aparente','body','7,9,16')
b('XG1',2062,2522,266,158,'Gota azul sobre os três terminais de XQ1 segundo o proprietário','disc','7,8,18,19')
for ref,x,y in [('C35',1583,2363),('C36',1649,2363),('C31',1716,2363),('C2',1914,2224),
                ('PC57',1802,1285),('PC59',1586,1268),('PC60',1521,1268),
                ('PC61',1456,1268),('PC6',493,1550),('PC7',691,1515),('PC8',844,1381),('PC9',906,1381)]:
    photos='7,8,19' if ref.startswith('C') else ('7,8,17' if ref=='PC57' else '7,9,15')
    b(ref,x,y,50,103,'Cerâmico, valor ilegível','body',photos)
b('C25',1967,1766,41,73,'Cerâmico, valor ilegível','body','7,8,17,19')
b('C38',2248,2645,31,60,'Cerâmico, valor ilegível','body','7,8,18,19')
b('PC18',1048,1342,66,34,'Cerâmico, valor ilegível','body','7,9,16')
for ref,x,y in [('C34',2049,1462),('C33',2006,1764),('R41',2373,1767),('R42',2373,1818),
                ('R47',2348,1818),('C21',2354,2451),('R22',2381,2451),('R23',2408,2451),
                ('R58',2441,2558),('R59',2441,2610),('C39',1897,1225),
                ('C40',1922,1225),('C41',2239,1208),('C42',2264,1208)]:
    b(ref,x,y,19,43,'Referência ou valor a conferir','small','7,8,17' if y<1900 else '7,8,18')
for ref,x,y in [('R34',2247,2716),('R39',2314,1901),('R46',2368,1901),('R61',1972,1904),
                ('R63',2218,1904),('R66',2218,1809)]:
    b(ref,x,y,43,19,'Referência ou valor a conferir','small','7,8,18')

# Face de baixo vista como na foto 7. A foto 16 está girada 90° no sentido horário.
# PC98 está entre PD16 e PU1. PC17 está no flanco oposto, junto a PR5 e PR6.
for ref,x,y in [('PC98',1101,1392),('PC17',1339,1342),('PR32',1020,1581),('PD15',1054,1581)]:
    b(ref,x,y,19,43,'Valor a conferir','small','7,9,16')
for ref,x,y in [('PC37',1182,1207),('PC38',1182,1182),('PR27',1284,1207),
                ('PR30',1075,1202),('PC97',1075,1227),('PR31',1075,1253),('PD14',1075,1291),
                ('PR82',1378,1253),('PR5',1378,1329),('PR6',1378,1355)]:
    b(ref,x,y,43,19,'Valor a conferir','small','7,9,16')

# Fileiras de peças sem designador individual legível nas fotos 21 e 22.
for i in range(3):
    b('XSM'+str(i+1),2248,2589-i*27,42,18,'Componente ao lado de U4. Referência encoberta','small','8,18,20,21')
for i in range(4):
    b('XSM'+str(i+4),2218 if i<2 else 1972,1873-(i%2)*31,41,18,'Componente ao lado de U9. Referência ilegível','small','8,17,18,22')

# Trechos aparentes, traçados pelo eixo na foto 7. Extremidades não são nets.
tracks = [
    [(588,1890),(525,1821),(372,1821),(233,1959),(222,2588),(344,2708)],
    [(588,1890),(637,1923),(713,1923)], [(841,1923),(841,1988),(728,2095)],
    [(387,1963),(387,2025),(561,2198),(655,2198),(730,2270)],
    [(730,2270),(642,2359),(542,2359),(481,2422),(695,2422)],
    [(481,2422),(474,2558)],[(451,2609),(406,2635)],[(344,2708),(476,2822),(673,2822)],
    [(1039,2044),(895,2196),(895,2388),(954,2452)],
    [(954,2452),(954,2523),(995,2568),(1172,2568),(1394,2774),(1702,2774)],
    [(1177,2714),(1044,2714),(945,2814)],[(1176,2708),(1358,2863),(1702,2863)],
    [(1175,2440),(1272,2440),(1386,2583)],[(1175,2440),(1175,2295),(1224,2254),(1384,2254)],
    [(1430,1889),(1391,1925),(1391,2072)],[(1461,2683),(1655,2550)],
    [(1733,1868),(1660,1868),(1592,1792),(1592,1655),(1555,1655)],
    [(2130,2389),(2197,2260)],[(2246,2521),(2350,2417)],[(2300,2171),(2375,2230),(2375,2409)],
    [(396,1406),(396,1612),(580,1612),(580,1552)],
    [(601,1575),(601,1611),(821,1611),(821,1582)],[(630,1524),(702,1524),(770,1524)],
    [(805,1496),(805,1427),(839,1427)],[(1028,1585),(1164,1437),(1164,1387)],
    [(1064,1585),(1190,1458),(1190,1393)],[(1087,1205),(1202,1158),(1240,1158),(1257,1207)],
    [(1663,1538),(1841,1538),(1891,1480),(2051,1480)],
    [(2051,1480),(2051,1416)],[(2051,1314),(2051,1268)],[(2050,1273),(2191,1273),(2191,1232)]
]
# A fileira da foto 15 passa por x ≈ 176, 224, 272, 321 e y ≈ 550.
# Centros equivalentes na foto 7, lidos da extremidade de maior y para a menor.
bridge_points = [(1176,2843),(1177,2714),(1172,2568),(1175,2440)]
pins = [(588,1890),(713,1923),(841,1923),(728,2095),(387,1963),(730,2270),
        (481,2422),(695,2422),(476,2822),(673,2822),(1039,2044),(954,2452),
        (1030,2306),bridge_points[3],bridge_points[2],bridge_points[1],(945,2814),bridge_points[0],
        (1386,2583),(1384,2254),(1430,1889),(1391,2072),(1461,2683),(1655,2550),
        (1857,2389),(2047,2389),(2130,2389),(2233,2389),(2090,2708),(2090,2795),
        (1555,1655),(1795,1605),(2078,1605),(270,1435),
        (399,1404),(432,1404),(466,1404),(500,1404),(564,1309),(588,1288),(614,1267),(642,1246)]

assert len({part[1] for part in parts}) == len(parts)
sx,sy = W/90,H/67.5
def mm(x,y):
    return x*sx,y*sy

# Saídas confirmadas pelo proprietário. Coordenadas das soldas na foto 7.
# Os pontos intermediários são ilustrativos, relativos ao centro de T1 (Y para cima).
def fios_t1():
    _,_,x,y,w,h,*_ = next(part for part in parts if part[1]=='T1')
    def fio(nome,cor,lado,foto,rgb,raio,solda,curva):
        u,v=verso(*solda)
        dx,dy=mm(u-x,y-v)
        pontos=[(a*w*sx,b*h*sy,z) for a,b,z in curva]+[(dx,dy,4),(dx,dy,0)]
        return dict(name=nome,color=cor,side=lado,photo=str(foto),rgb=rgb,radius=raio,
                    pos=solda,path=pontos)
    return [
        fio('T1_YELLOW','Dourado (amarelo)','inferior',20,'e5a321',.66,(1655,2550),
            [(.26,-.42,5),(.34,-.48,6),(.48,-.55,6)]),
        fio('T1_WHITE','Branco','superior',22,'f4f2e9',.93,(2078,1605),
            [(.05,.34,22),(.05,.40,25),(.05,.52,25),(.05,.60,19)]),
        fio('T1_BLACK','Preto','superior',22,'17181b',.94,(1795,1605),
            [(-.03,.34,22),(-.03,.40,25),(-.03,.52,25),(.08,.61,23),(.34,.62,17)])]

fios = fios_t1()
assert all(f['pos'] in pins for f in fios)
def xy(x,y):
    return f'{x:.4f} {y:.4f}'
def board(x,y):
    return xy(148.5-W/2+x*sx,105-H/2+y*sy)
def rotate(x,y,a):
    c,s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return c*x-s*y, s*x+c*y
def uid(key):
    return f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, "dm/11-03259-07/"+key)}")'
def stroke(w,st='solid'):
    return f'(stroke (width {w:.4f}) (type {st}))'
def font(h, back=False):
    return f'(effects (font (size {xy(h,h)}) (thickness {h*.15:.4f}))'+(' (justify mirror)' if back else '')+')'
def outline_shape(w,h,kind):
    if kind=='can':
        return [(.5*w*math.cos(k*math.pi/24),.5*w*math.sin(k*math.pi/24)) for k in range(48)]
    if kind=='disc':
        return [(.5*w*math.cos(k*math.pi/18),.5*h*math.sin(k*math.pi/18)) for k in range(36)]
    a,b = w/2,h/2
    d=min(.55,a/3,b/3)
    return [(-a,-b+d),(-a+d,-b),(a-d,-b),(a,-b+d),(a,b-d),(a-d,b),(-a+d,b),(-a,b-d)]

def make_board():
    k=['''(kicad_pcb (version 20241229) (generator "mapa_fotografico_dm")
    (general (thickness %.4f)) (paper "A4")
    (title_block (title "11-03259-07 | Implantação fotográfica") (rev "R0")
       (comment 1 "Escala aproximada. Sem cobre elétrico. Não fabricar."))
    (layers
      (0 "F.Cu" signal) (2 "B.Cu" signal)
      (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive")
      (13 "F.Paste" user) (15 "B.Paste" user)
      (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen")
      (1 "F.Mask" user) (3 "B.Mask" user)
      (17 "Dwgs.User" user "Verso - eixos aparentes")
      (19 "Cmts.User" user "Notas do mapa")
      (21 "Eco1.User" user "Verso - soldas")
      (23 "Eco2.User" user "User.Eco2")
      (25 "Edge.Cuts" user) (27 "Margin" user)
      (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard")
      (35 "F.Fab" user) (33 "B.Fab" user))
    (setup (pad_to_mask_clearance 0))
    (net 0 "")''' % p.espessura]
    for i,(a,c) in enumerate(zip(outline,outline[1:]+outline[:1])):
        k.append(f'(gr_line (start {board(*a)}) (end {board(*c)}) {stroke(.1)} (layer "Edge.Cuts") {uid(f"edge{i}")})')
    for i,(x,y,d) in enumerate(holes):
        k.append(f'(gr_circle (center {board(x,y)}) (end {board(x+d/2,y)}) {stroke(.1)} (fill none) (layer "Edge.Cuts") {uid(f"hole{i}")})')
    for idx,line in enumerate(tracks):
        for j,(a,c) in enumerate(zip(line,line[1:])):
            k.append(f'(gr_line (start {board(*verso(*a))}) (end {board(*verso(*c))}) {stroke(.16*S)} (layer "Dwgs.User") {uid(f"trace{idx}-{j}")})')
    for i,(a,c) in enumerate(pins):
        x,y=verso(a,c)
        r=.27 if c<1500 else .46
        k.append(f'(gr_circle (center {board(x,y)}) (end {board(x+r,y)}) {stroke(.13*S)} (fill none) (layer "Eco1.User") {uid(f"solder{i}")})')
    k.append(f'(gr_text "XBR1 ?" (at {board(*verso(1110,2375))}) (layer "Eco1.User") {uid("xbr1_obs")} {font(.88*S,True)})')
    for a,c,t in [(1795,1650,'T1_BLACK'),(2078,1650,'T1_WHITE'),(1655,2518,'T1_YELLOW'),(2190,2949,'11-03259-07')]:
        k.append(f'(gr_text "{t}" (at {board(*verso(a,c))}) (layer "B.SilkS") {uid("serial"+t)} {font(.82*S,True)})')
    for side,ref,x,y,w,h,desc,kind,photos,caption,angle in parts:
        back=side=='B'
        shape=outline_shape(w,h,kind)
        local=lambda a,b: xy(*mm(*rotate(a,b,-angle if back else angle)))
        k.append(f'(footprint "FotoDM_{kind}" (layer "{side}.Cu") {uid(ref)} (at {board(x,y)})')
        obs=''
        if ref=='T1':
            obs=' | Segundo o proprietário: '+', '.join(f"{f['color']} ({f['side']}) em {f['name']}" for f in fios)
        k.append(f'(descr "Fotos {photos} | {desc} | Posição aproximada{obs}")')
        label_h=min(1.45 if side=='F' else .94, max(w,h)*.72/(.95*len(ref)), min(w,h)*.61)*S
        orient=90 if h>w*1.2 and not caption else 0
        shift=-min(1.12,h*.213) if caption and not orient else 0
        if caption:
            label_h=min(label_h,h*.265*S,w*.82*S/len(ref))
        layer='SilkS' if label_h>=.805 else 'Fab'
        k.append(f'(property "Reference" "{ref}" (at {xy(0,shift*sy)} {orient}) (layer "{side}.{layer}") {uid(ref+"r")} {font(label_h,back)})')
        k.append(f'(property "Value" "{desc}" (at 0 0) (layer "{side}.Fab") (hide yes) {uid(ref+"v")} {font(.8,back)})')
        k.append(f'(attr board_only exclude_from_pos_files exclude_from_bom)')
        if caption:
            lab=min(1.15, w*.72/len(caption),h*.2)*S
            layer='SilkS' if lab>=.805 else 'Fab'
            k.append(f'(fp_text user "{caption}" (at {xy(0,-shift*sy)} 0) (layer "{side}.{layer}") {uid(ref+"c")} {font(lab,back)})')
        for i,(a,c) in enumerate(zip(shape,shape[1:]+shape[:1])):
            line=stroke((.15 if side=='F' else .067)*S, 'dash' if kind=='empty' else 'solid')
            k.append(f'(fp_line (start {local(*a)}) (end {local(*c)}) {line} (layer "{side}.Fab") {uid(ref+"e"+str(i))})')
        k.append(model(HERE,ref,kind,w*sx,h*sy,angle,fios if ref=='T1' else []))
        k.append(')')
    for side in ('F','B'):
        k.append(f'(footprint "Anotacao3D_{side}" (locked yes) (layer "{side}.Cu") {uid("anotacao"+side)} (at 148.5 105)')
        k.append(f'(property "Reference" "FIG_{side}" (at 0 0) (layer "{side}.Fab") (hide yes) {uid("fig"+side)} {font(.85,side=="B")})')
        k.append('(descr "Anotação gráfica. Aros e marcas de solda ilustrativos.") (attr board_only exclude_from_pos_files exclude_from_bom)')
        k.append(overlay(HERE,side,holes,tracks,pins,bridge_points,sx,sy,verso))
        k.append(')')
    for i,(msg,y,ht) in enumerate([
        ('11-03259-07    /    IMPLANTAÇÃO FOTOGRÁFICA    /    R0',-7,1.75),
        (f'Base de desenho {W:g} × {H:g} mm   |   contorno e posições aproximados',-3,1.08),
        ('X = nome local   |   Tracejado = posição livre   |   Dwgs.User = traços aparentes no verso',71,1.02),
        ('SEM REDES ELÉTRICAS   /   NÃO FABRICAR',75,1.45)]):
        k.append(f'(gr_text "{msg}" (at {board(45,y)}) (layer "Cmts.User") {uid("note"+str(i))} {font(ht*S)})')
    k.append(')')
    (HERE/'Mapa_DM.kicad_pcb').write_text('\n'.join(k)+'\n',encoding='utf-8')
    pro=HERE/'Mapa_DM.kicad_pro'
    if not pro.exists():
        template=HERE.parent/'.local/KiCad/share/kicad/template/kicad.kicad_pro'
        obj=json.loads(template.read_text(encoding='utf-8')) if template.exists() else {'meta':{'version':1}}
        obj['meta']['filename']=pro.name
        pro.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
    with (HERE/'posicoes.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream,delimiter=';')
        writer.writerow(['face','referencia','x_aprox_mm','y_aprox_mm','largura_local_mm','altura_local_mm','angulo_na_foto_graus','descricao','fotos','tipo'])
        for side,ref,x,y,w,h,desc,kind,photos,caption,angle in parts:
            writer.writerow([side,ref,*[f'{v:.2f}'.replace('.',',') for v in (*mm(x,y),*mm(w,h))],angle,desc,photos,kind])

def make_svg(side):
    back=side=='B'
    vw,vh=1800,1350*(sy/sx)
    gx,gy=vw/90,vh/67.5
    doc=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1960" height="{vh+410:.2f}" viewBox="0 0 1960 {vh+410:.2f}">',
         '<style>text{font-family:Segoe UI,Arial,sans-serif}g.item:hover .corpo{stroke:#fff;stroke-width:4;fill:#325f70}</style>',
         '<rect width="100%" height="100%" fill="#0b1824"/>']
    def label(x,y,t,size=25,color='#f5fafb',bold=False,align='start',angle=0):
        doc.append(f'<text transform="translate({x:.2f} {y:.2f}) rotate({angle})" text-anchor="{align}" font-size="{size:.2f}" font-weight="{700 if bold else 400}" fill="{color}">{escape(t)}</text>')
    def line(a,c,x,y,col,width=2):
        doc.append(f'<path d="M{a:g} {c:g} L{x:g} {y:g}" stroke="{col}" stroke-width="{width}"/>')
    def xyview(x,y):
        return gx*(90-x if back else x), gy*y
    def points(vertices):
        return ' '.join('%.2f,%.2f'%xyview(x,y) for x,y in vertices)
    teal,gold,muted='#62e1cb','#ffca72','#b9d1d6'
    label(80,62,'DREAM ROUTER    /    FONTE    /    11-03259-07',25,teal,True)
    label(80,137,'Verso   /   trilhas aparentes' if back else 'Frente   /   componentes',58,'#f4f8fa',True)
    label(1880,62,'R0     •     IMPLANTAÇÃO APROXIMADA',24,gold,True,'end')
    label(1880,133,'Vista da foto 7   ·   espelhada em relação à frente' if back else 'Vista da foto 1   ·   entrada CA à direita',27,muted,False,'end')
    doc.append('<g transform="translate(80 198)">')
    doc.append(f'<polygon points="{points(outline)}" fill="#113637" stroke="#57a69a" stroke-width="3"/>')
    for x,y,d in holes:
        cx,cy=xyview(x,y)
        doc.append(f'<circle cx="{cx}" cy="{cy}" r="{d*gx/2+6}" fill="#0b1824" stroke="#c3935d" stroke-width="12"/>')
    if back:
        for trace in tracks:
            doc.append(f'<polyline points="{points([verso(a,c) for a,c in trace])}" fill="none" stroke="#82bdb3" stroke-opacity=".8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        for a,c in pins:
            x,y=xyview(*verso(a,c))
            color=gold if (a,c) in bridge_points else '#bae6dd'
            doc.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{5 if c<1500 else 10}" fill="#0e222a" stroke="{color}" stroke-width="3"/>')
        label(*xyview(*verso(1110,2375)),'XBR1 ?',19,gold,True,'middle')
        for fio in fios:
            px,py=xyview(*verso(*fio['pos']))
            doc.append(f'<g><title>T1 · {fio["color"]} · saída {fio["side"]} segundo o proprietário</title>')
            doc.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="8" fill="#{fio["rgb"]}"/>')
            label(px,py-20 if fio['side']=='inferior' else py+34,fio['name'],18,muted,True,'middle')
            doc.append('</g>')
    for face,ref,x,y,w,h,desc,kind,photos,caption,angle in parts:
        if face!=side:
            continue
        a,b=xyview(x,y)
        w,h=w*gx,h*gy
        stroke='#99c6bf'
        fill='#193439'
        if kind in ('coil','trafo'): stroke,fill=gold,'#544328'
        if kind=='chip': stroke,fill='#94b5ee','#152333'
        if kind=='can': stroke,fill='#9ccffe','#1e425f'
        if kind=='conn': stroke,fill='#dfecf2','#3e5259'
        if kind=='disc': stroke,fill=('#8caaff','#183e59') if ref!='MOV1' else (gold,'#544328')
        if kind=='empty': stroke,fill='#a7c0bc','#113637'
        if kind=='small': stroke,fill='#86b1a6','#133033'
        doc.append(f'<g class="item" transform="translate({a:.2f} {b:.2f})"><title>{escape(ref+" • "+desc+" • fotos "+photos)}</title>')
        dash=' stroke-dasharray="6 5"' if kind=='empty' else ''
        lineweight=min(3.2,min(w,h)*.067)
        shape=' '.join('%.2f,%.2f'%(u,v) for u,v in outline_shape(w,h,kind))
        doc.append(f'<g transform="rotate({angle})"><polygon class="corpo" points="{shape}" fill="{fill}" stroke="{stroke}" stroke-width="{lineweight}"{dash}/>')
        if kind=='can':
            doc.append(f'<circle r="{w*.437}" fill="none" stroke="#80b3df" stroke-width="1.5"/>')
        if kind in ('coil','trafo'):
            for delta in [-1,1]:
                for n in range(9):
                    line(-w*.38,delta*h*(.24+.022*n),w*.38,delta*h*(.24+.022*n),'#c09954',2.4)
        if kind=='chip' and ref in ('PU1','U4'):
            for delta in [-1,1]:
                count=10 if ref=='PU1' else 5
                for n in range(count):
                    if ref=='PU1':
                        line(delta*w*.55,h*((n+.5)/count-.5),delta*w*.49,h*((n+.5)/count-.5),'#b1bed7',3)
                    else:
                        line(w*((n+.5)/count-.5),delta*h*.55,w*((n+.5)/count-.5),delta*h*.49,'#b1bed7',3)
        doc.append('</g>')
        vertical=h>w*1.18 and kind!='can' and not caption
        fs=min(36 if not back else 25, max(w,h)*1.12/len(ref), min(w,h)*.67)
        if caption:
            fs=min(fs,h*.32)
        color=gold if ref.startswith('X') else '#f2f6f5'
        if ref=='XBR1':
            label(fs*.335,0,ref+'   '+caption,fs,color,True,'middle',-90)
        else:
            label(0 if not vertical else fs*.335,fs*.34-(fs*.63 if caption else 0) if not vertical else 0,ref,fs,color,True,'middle',-90 if vertical else angle)
        if caption and ref!='XBR1':
            fc=min(29,fs*.8,w*1.22/len(caption))
            label(0,fs*.91,caption,fc,'#e3efef',False,'middle',angle)
        doc.append('</g>')
    doc.append('</g>')
    label(80,vh+268,'X  ·  referência local',25,gold,True)
    label(412,vh+268,'Tracejado  ·  posição aparentemente livre',25,muted)
    label(1880,vh+268,'Linhas e círculos  ·  trechos e soldas observados' if back else 'Os valores junto aos capacitores estão em µF e V.',25,teal,False,'end')
    line(80,vh+302,1880,vh+302,'#34505a')
    label(80,vh+359,'Escala provisória   ·   sem pinagem ou cobre elétrico   ·   não fabricar',26,'#d9e6e8',True)
    label(1880,vh+359,f'{sum(1 for item in parts if item[0]==side)} posições nesta face',25,muted,False,'end')
    doc.append('</svg>')
    (HERE/('verso.svg' if back else 'frente.svg')).write_text('\n'.join(doc)+'\n',encoding='utf-8')

if __name__=='__main__':
    make_board()
    for face in 'FB':
        make_svg(face)
    print(f'{len(parts)} posições. {len(tracks)} traços. {len(pins)} pontos observados.')
