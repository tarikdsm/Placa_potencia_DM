"""Gera o levantamento gráfico e elétrico parcial em KiCad, sem bibliotecas externas.

As linhas tracejadas são desenhos. Apenas fios contínuos entram na netlist.
Coordenadas em unidades de 50 mil, com a origem no canto superior esquerdo.
"""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import json


BASE = Path(__file__).resolve().parent
NAME = "Fonte_DM"
REV = "08"
navy, ink, teal, amber, rule, muted = ("15324B", "223E52", "007A73", "AD540B", "B9CAD1", "50677A")
def mm(n):
    return f"{n*1.27:.4f}".rstrip("0").rstrip(".")
def q(s):
    return json.dumps(str(s), ensure_ascii=False)
def pair(x,y):
    return f"{mm(x)} {mm(y)}"
def uuid(k):
    return q(uuid5(NAMESPACE_URL, NAME + "/" + str(k)))
def color(c):
    return "(color " + " ".join(str(x) for x in bytes.fromhex(c)) + " 1)"
def stroke(c, w=.32, kind="solid"):
    return f"(stroke (width {w}) (type {kind}) {color(c)})"
def font(sz=1.5,c=ink,align="left",bold=False):
    justify = f"(justify {align})" if align else ""
    return f'(effects (font (size {sz} {sz}) (bold {"yes" if bold else "no"}) {color(c)}) {justify})'
def pts(points):
    return "(pts " + " ".join(f"(xy {pair(*p)})" for p in points) + ")"
items, library, parts = [], {}, {}
def add(s):
    items.append(f'({s} (uuid {uuid(len(items))}))')
def note(x,y,s,sz=1.72,c=ink,a="left",bold=False):
    add(f'text {q(s)} (exclude_from_sim yes) (at {pair(x,y)} 0) {font(sz,c,a,bold)}')
def line(*p,c=rule,w=.24,k="solid"):
    add(f"polyline {pts(p)} {stroke(c,w,k)} (fill (type none))")
def guess(*p):
    line(*p,c=amber,w=.38,k="dash")
def wire(*p):
    for a,b in zip(p,p[1:]):
        add(f"wire {pts([a,b])} {stroke(teal,.42)}")
def dot(*p):
    for x,y in p:
        add(f"junction (at {pair(x,y)}) (diameter 1.25) {color(teal)}")
def arrow(x,y,r=1):
    line((x-2*r,y-1),(x,y),(x-2*r,y+1),c=amber,w=.45)
def bar(x,y,w,s):
    line((x,y),(x+w,y),w=.5,c=navy)
    note(x,y+4,s,2.15,navy,bold=True)
def info(x,y,*texts):
    for n,t in enumerate(texts):
        note(x,y+4*n,t,1.87,muted)
def tag(x,y,s):
    note(x,y,s,1.65,teal,bold=True)
def shape(*p,w=.4):
    return f" (polyline {pts(p)} {stroke(navy,w)} (fill (type none)))"
def box(a,b):
    return shape((-a,b),(a,b),(a,-b),(-a,-b),(-a,b))
def st(s,x=0,y=0,sz=1.53):
    return f' (text {q(s)} (at {pair(x,y)} 0) {font(sz,navy,"",True)})'
def new(kind, graphic, pinlist=()):
    pp = ""
    for i,(x,y,angle,length) in enumerate(pinlist,1):
        pp += f'(pin passive line (at {pair(x,y)} {angle}) (length {mm(length)}) (name "~" {font(1)}) (number "{i}" {font(1)}))'
    library[kind] = (f'''(symbol "Levantamento:{kind}"
    (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))
    (exclude_from_sim yes) (in_bom no) (on_board no)
    (property "Reference" "X" (at 0 0 0) {font()})
    (property "Value" "{kind}" (at 0 0 0) {font()})
    (symbol "{kind}_0_1" {graphic})
    (symbol "{kind}_1_1" {pp}))''', len(pinlist))
def component(kind,ref,val,x,y,dx=0,dy=-8,a="",ev=""):
    assert ref not in parts
    parts[ref]=(kind,x,y)
    pins="".join(f'(pin "{i}" (uuid {uuid(ref+"-"+str(i))}))' for i in range(1,library[kind][1]+1))
    props=""
    for n,(key,v) in enumerate([("Reference",ref),("Value",val)]):
        props += f'(property "{key}" {q(v)} (at {pair(x+dx,y+dy+n*3.1)} 0) {font(1.68 if n==0 else 1.53,navy if n==0 else muted,a,n==0)})'
    props += f'(property "Evidência" {q(ev)} (at {pair(x,y)} 0) (effects (font (size 1 1)) (hide yes)))'
    items.append(f'''(symbol (lib_id "Levantamento:{kind}") (at {pair(x,y)} 0)
    (unit 1) (exclude_from_sim yes) (in_bom no) (on_board no) (dnp {"yes" if ref=="D2" else "no"})
    (uuid {uuid(ref)}) {props} {pins}
    (instances (project "{NAME}" (path "/{uuid("root")[1:-1]}" (reference "{ref}") (unit 1)))))''')

V=[(0,5,270,2),(0,-5,90,2)]
H=[(-6,0,0,2),(6,0,180,2)]
new("R",box(1,3),V)
new("RH",box(4,1),H)
new("Diodo_sem_polaridade",box(1.55,3)+st("D"),V)
new("Diodo_horizontal",box(4,1.55)+st("D"),H)
new("Ilhas_livres",shape((-4,-1),(-4,1),(-3,1),(-3,-1),(-4,-1))+shape((4,-1),(4,1),(3,1),(3,-1),(4,-1)),H)
point=f"(circle (center 0 0) (radius {mm(1.1)}) {stroke(navy,.4)} (fill (type none)))"
new("Solda",point,[(0,-3,90,1.9)])
new("Solda_lateral",point,[(-3,0,0,1.9)])
new("Varistor",box(1,3)+shape((-2,0),(-2,-2),(2,2),(2,0)),V)
new("Fusivel",box(4,1.2)+shape((-4,0),(4,0)),H)
new("C",shape((-2,.6),(2,.6),w=.55)+shape((-2,-.6),(2,-.6),w=.55),
    [(0,5,270,4.4),(0,-5,90,4.4)])
def winding():
    return ''.join(f'(arc (start {pair(x,0)}) (mid {pair(x+1,1)}) (end {pair(x+2,0)}) {stroke(navy,.36)} (fill (type none)))' for x in (-4,-2,0,2))
new("Indutor",winding(),H)
new("Entrada",box(3,14)+st("J",0,0)+st("A",0,12)+st("B",0,-12),[(6,12,180,3),(6,-12,180,3)])
new("Filtro",box(6,14)+st("EMI")+shape((-6,12),(6,12))+shape((-6,-12),(6,-12)),
    [(-9,12,0,3),(-9,-12,0,3),(9,12,180,3),(9,-12,180,3)])
new("Ponte",box(6,14)+st("CA",-3)+st("CC",3)+st("~",-4,12)+st("~",-4,-12)+st("?",4,12)+st("?",4,-12))
coils=""
for sign in [-1,1]:
    coils+=shape((sign,-6),(sign,6))
    coils+=shape((8*sign,6),(4*sign,6),*( ((3 if i%2 else 4)*sign,6-i) for i in range(1,13)),(8*sign,-6))
new("Trafo",coils)
new("Chave",box(5,4)+st("CH ?"))
new("Retificador",box(6,3)+st("RET"))
new("Controle",box(9,5)+st("CTRL"))
new("Feedback",box(9,5)+st("REF ?"))
new("Optico",box(11,5)+st("LUZ",5,0)+shape((0,-4),(0,4))+shape((-3,0),(-8,0))+shape((-6,2),(-8,0),(-6,-2)))
new("Potencia",box(5,3)+st("Q"))
new("Saida",box(3,5)+''.join(shape((-1,i),(1,i),w=.58) for i in [-3,-1,1,3]))

# Cabeçalho
tag(11,9,"UBIQUITI DREAM ROUTER (UDR)     /     FONTE INTERNA     /     LEVANTAMENTO FOTOGRÁFICO")
note(320,9,f"REV. {REV}     /     PLACA 11-03259-07     /     ETIQUETA 113-03259-12",1.68,muted,"right")
note(11,18,"UDR    /    Da entrada de rede às saídas de 22 V e 54 V",4.4,navy,bold=True)
note(320,18,"ESQUEMA PARCIAL",2.2,amber,"right",True)
line((11,26),(23,26),c=teal,w=.45)
note(26,26,"Cobre aparente nas fotos, sem teste elétrico",1.65)
guess((107,26),(119,26))
note(122,26,"Hipótese funcional, fora da lista de conexões",1.65)
note(220,26,"X no início designa referência provisória. O sinal ? indica dúvida.",1.65,muted)

# Caminho provável até o primeiro barramento
bar(11,33,123,"01    Proteção e filtro de entrada")
bar(139,33,93,"02    Retificação e chaveamento")
bar(237,33,83,"03    Isolação e saída principal")
component("Entrada","J1","2 vias",16,66,0,-21,ev="Fotos 1, 5, 7, 10")
component("Fusivel","XF1","392   T2A 250V",36,54,ev="M10 e fotos 5, 6 e 11. Fusível de ação retardada, 2 A, 250 V. Marcação 392.")
component("Varistor","MOV1","TVR 10511",50,66,3,-1.5,"left","Foto 11")
component("C","C23","Filme ?",68,66,3,-1.5,"left","Fotos 5 e 12. Referência a confirmar.")
component("R","R73","1 MΩ",87,60,3,-1.5,"left","Fotos 7, 9. Código 105.")
component("R","R72","1 MΩ",87,72,3,-1.5,"left","Fotos 7, 9. Código 105.")
component("Filtro","XL1","Choque duplo",108,66,0,-21,ev="Fotos 1, 5, 7, 12. Pareamento das bobinas a confirmar.")
component("C","XC5","Filme ?",126,66,3,-1.5,"left","Fotos 1, 5, 11")
wire((22,54),(30,54))
for y,xx in [(54,42),(78,22)]:
    wire((xx,y),(50,y),(68,y),(87,y),(99,y))
    dot((50,y),(68,y),(87,y))
    guess((117,y),(143,y))
wire((50,54),(50,61));wire((50,71),(50,78))
wire((68,54),(68,61));wire((68,71),(68,78))
wire((87,54),(87,55));wire((87,65),(87,67));wire((87,77),(87,78))
guess((126,54),(126,61));guess((126,71),(126,78))
component("Ponte","XBR1","Ponte ?  …406",149,66,0,-21,ev="Fotos 7, 9, 15 e 23. Vídeo do WhatsApp a 30,6 s. Ver XBA1 e XBA2 no detalhe 06. Quatro terminais e sufixo 406 relatados pelo proprietário. Ponte provável. Modelo, ordem e polaridade sem confirmação.")
component("C","XC1","68 µF / 400 V",166,66,3,-1.5,"left","Fotos 11 e 13")
component("C","XC2","33 µF / 400 V",188,66,3,-1.5,"left","Fotos 1, 12 e 13. CapXon 33 µF / 400 V conforme leitura do proprietário. Ligação em paralelo a verificar.")
component("Chave","XQ1","3 terminais",212,62,7,-1.5,"left","Fotos 12 e 20. IMG_9554 a 10,8 s. O proprietário confirma que a gota azul XG1 cobre os três terminais da peça preta colada a T1. Função de chave hipotética. Modelo e pinagem desconhecidos.")
component("R","R20","0,47 Ω",212,73,4,-1.5,"left","Fotos 8, 19 e 20. Código R470. Próximo de XG1. Função de sensor de corrente a confirmar.")
guess((155,54),(241,54));guess((155,78),(212,78));guess((212,66),(212,68))
for x in (166,188):
    guess((x,54),(x,61));guess((x,71),(x,78))
guess((241,66),(233,66),(233,56.5),(212,56.5),(212,58))
component("Trafo","T1","ATQ27",249,60,0,-15,ev="ATQ27 / 455 / 2223 M. Fotos 2, 3, 4, 7, 12, 20 e 22. O proprietário confirmou as soldas no verso. Na frente, o fio dourado (amarelo) sai por baixo e vai a T1_YELLOW. Por cima saem o branco para T1_WHITE e o preto para T1_BLACK. Enrolamentos não reconstruídos.")
component("Retificador","D6","10T100",272,54,ev="M03 e fotos 8, 17, 19 e 22. D6 traz 10T100. D11 traz DX e o mesmo emblema em M04. Modelos e fabricante em aberto.")
component("C","XC3","330 µF / 35 V",284,66,3,-1.5,"left","Fotos 1, 3 e 12")
component("C","XC4","330 µF / 35 V",304,66,3,-1.5,"left","Fotos 1, 3 e 12")
guess((257,54),(266,54));guess((278,54),(318,54));arrow(318,54)
guess((257,66),(260,66),(260,78),(318,78))
for x in (284,304):
    guess((x,54),(x,61));guess((x,71),(x,78))
note(318,49,"22 V ?",2,amber,"right",True)
info(11,86,"A e B são nomes locais. O traço de A passa pelo fusível. Na foto 7, B chega",
    "ao disco amarelo e a R72. R72 e R73 parecem formar uma cadeia de 2 MΩ.",
    "XBR1 é a provável ponte de quatro terminais com final 406. Na foto 15, as",
    "trilhas do filtro chegam ao par central. A polaridade dos extremos é incerta.")
info(139,86,"O proprietário confirma que a gota azul XG1 (foto 20) cobre os",
    "três terminais de XQ1, peça preta colada a T1. Pinagem incerta.",
    "XQ1 como chave e R20 como sensor de corrente são hipóteses.",
    "O paralelo de XC2 (CapXon, segundo o proprietário) com XC1 é incerto.")
info(237,87,"T1 (topo)   Branco em T1_WHITE e preto em T1_BLACK.",
    "T1 (base)   Dourado (amarelo) em T1_YELLOW.",
    "Soldas informadas pelo proprietário. Fase de T1 incerta.")

# Malha isolada e conversor secundário
bar(11,104,123,"04    Retorno do sinal de regulação")
bar(139,104,181,"05    Hipótese de elevação em corrente contínua")
for x,kind,ref,val,ev in [
    (28,"Controle","U4","uP9307PSAA","M01 e fotos 8 e 18. Dez terminais. uP9307PSAA / DFCG000.01 / 2210. Pinagem em aberto."),
    (72,"Optico","U8","LTV-1008 ?","M02 e fotos 7, 8 e 18. M19 / 1008 • X. Provável optoacoplador Lite-On LTV-1008. Variante em aberto."),
    (116,"Feedback","U7","T4A3","M06 e fotos 8, 17 e 18. T4A3, três terminais. Provável TL432AI em SOT-23. TI e HGSEMI usam esta marca. A pinagem do TL431 da TI difere em DBZ.")
]:
    component(kind,ref,val,x,133,0,-13,ev=ev)
guess((107,133),(83,133));arrow(83,133,-1)
guess((61,133),(37,133));arrow(37,133,-1)
note(28,144,"PRIMÁRIO",1.78,amber,"",True)
note(72,144,"BARREIRA",1.78,muted,"",True)
note(116,144,"SECUNDÁRIO",1.78,teal,"",True)
info(11,153,"U7 (T4A3, M06) sugere TL432AI. U8 (1008 • X, M02) sugere LTV-1008.",
    "U8 pode levar o sinal de erro de U7 a U4 (M01). O divisor segue em aberto.",
    "A classe de segurança de C17 é desconhecida. R1 perto de U8 exibe R30 (0,30 Ω).")
note(140,118,"22 V ?",1.93,amber,"left",True)
note(319,118,"54 V ?",1.93,amber,"right",True)
component("C","PC58","47 µF / 35 V",146,139,3,-1.5,"left","Fotos 5 e 6")
component("RH","PR22","60 mΩ",170,122,ev="Foto 9. Código R060.")
component("RH","PR78","60 mΩ",170,132,0,5,ev="Foto 9. Código R060.")
component("Indutor","XL2","121",212,127,ev="Fotos 5 e 6. Confirmar indutância.")
component("Potencia","PQ9","D011 / N10R",191,127,0,-10,ev="M09 e fotos 5 e 6. D011 / N10R / 1L01. Compatível com CYStek MTD011N10RH8 e Kingwell KWD011N10RH8. Função de desconexão a confirmar.")
component("Potencia","PQ16","B030 / N10R",247,127,0,-10,ev="M08 à direita e foto 5. B030 / N10R. Compatível com CYStek MTB030N10RH8. Comando por HO a confirmar.")
component("Potencia","PQ17","B030 / N10R",230,139,8,-1.5,"left","M07, M08 à esquerda e foto 5. B030 / N10R / 1G01. Compatível com CYStek MTB030N10RH8. Comando por LO a confirmar.")
component("C","PC64","18 µF / 63 V",264,139,3,-1.5,"left","Fotos 5 e 6")
component("Indutor","PL10","1R0",287,127,ev="Foto 9. Pareamento com a saída de 54 V a verificar.")
component("C","PC5","18 µF / 63 V",300,139,3,-1.5,"left","Fotos 5 e 6")
guess((139,127),(159,127));guess((146,127),(146,134));guess((146,144),(146,151),(318,151))
for x1,x2 in [(159,164),(181,176)]:
    wire((x2,122),(x1,122),(x1,127),(x1,132),(x2,132))
guess((181,127),(186,127));guess((196,127),(206,127))
guess((218,127),(242,127));guess((230,127),(230,136));guess((230,142),(230,151))
component("Controle","PU1","LM5121 MH",201,141,-12,-1.5,"right",ev="M05 e foto 16. Marcação LM5121 e MH, 20 terminais. Ficha TI SNVS963C, pp. 1 e 3.")
guess((194,136),(194,130))
def up(x,y):
    line((x-1,y+2),(x,y),(x+1,y+2),c=amber,w=.42)
up(194,130)
guess((210,141),(225,141)); arrow(225,141)
guess((210,138),(218,138),(218,133),(229,133))
guess((231,133),(247,133),(247,130))
up(247,130)
note(196,133,"2 DG",1.5,amber)
note(238,131,"19 HO",1.5,amber,"")
note(217,143.5,"16 LO",1.5,amber,"")
guess((252,127),(281,127));guess((293,127),(318,127));arrow(318,127)
for x in [264,300]:
    guess((x,127),(x,134));guess((x,144),(x,151))
info(139,156,"PU1 (M05) é o LM5121. A TI define os pinos DG, HO e LO. As trilhas até as três portas ainda estão por confirmar.",
    "M07 e M08 mostram B030 em PQ17 e PQ16. PQ9 (M09) traz D011. A função de cada MOSFET é hipotética.",
    "PR22 e PR78 em paralelo dariam 30 mΩ. M01 a M10 identificam as micrografias no mapa fotográfico.")

# Faixa inferior de evidências
bar(11,174,176,"06    Trilhas do primário  /  fotos 21 a 23")
bar(192,174,62,"07    Filtros do secundário")
bar(259,174,61,"08    Chicotes de saída")
for x,kind,ref,val in [(48,"C","C2","?"),(61,"R","R37","2613"),(74,"R","R38","2613"),(90,"C","C31","?"),(103,"C","C36","?"),(116,"C","C35","?"),(196,"C","PC59","?"),(211,"C","PC60","?"),(226,"C","PC61","?"),(241,"C","PC57","?")]:
    component(kind,ref,val,x,195,3.5,-1.4,"left","Fotos 7, 8, 9 e 22" if x>=190 else "Fotos 8, 18, 19, 21, 22 e 23")
for xs in [(48,61,74),(90,103,116),(196,211,226)]:
    for y in [188,202]:
        wire(*[(x,y) for x in xs])
        for x in xs: wire((x,y),(x,190 if y==188 else 200))
        dot((xs[1],y))
for i,x in enumerate((14,31,48),2):
    component("Solda",f"XS{i}","",x,185,2.6,-.2,"left",f"Fotos 21 e 22. Solda {i} de quatro, da esquerda para a direita, na fileira visível abaixo de XG1. Numeração local.")
component("Diodo_sem_polaridade","D9","A7",14,195,3.5,-1.4,"left","Fotos 21 e 22. A ilha à direita segue até XS2. Polaridade em aberto.")
component("Diodo_sem_polaridade","D10","?",31,195,3.5,-1.4,"left","Fotos 21 e 22. O lado superior vai a XS3. O inferior parece compartilhar cobre com C2, R37 e R38.")
wire((14,188),(14,190))
wire((31,188),(31,190))
wire((31,200),(31,202),(48,202))
dot((48,202),(48,188))
component("RH","R4","20 kΩ",135,195,0,-7,ev="Fotos 19 e 23. Marcação 2002. Pista visível até as ilhas de D1 e D2.")
component("Ilhas_livres","D2","Vazio",157,189,0,-6,ev="Fotos 15 e 23. Par de ilhas sem componente. A ilha direita segue para XBA1.")
component("Diodo_horizontal","D1","A7",157,201,0,-7,ev="Fotos 8, 19 e 23. Ilha direita segue para XBA2. Polaridade em aberto.")
wire((141,195),(146,195))
wire((151,189),(146,189),(146,195),(146,201),(151,201))
dot((146,195))
for i,y in enumerate((189,201),1):
    component("Solda_lateral",f"XBA{i}","",173,y,2.7,0,"left",f"Foto 23. Solda central {'superior' if i==1 else 'inferior'} do provável XBR1. Índice local.")
    wire((163,y),(170,y))
info(11,208,"XS2, XS3 e XS4 identificam soldas da fileira abaixo da gota na foto 22. XBA1 e XBA2 são o par central de XBR1 na foto 23.",
     "O símbolo D omite polaridade. D2 e R21 estão sem componente. R37 e R38 exibem 2613 (261 kΩ).")
info(192,208,"PC57 fica do outro lado de PL2.",
    "L7 e PL10 exibem 1R0.")
component("Saida","J3","22 V",265,195,6,-1.5,"left","Fotos 5 e 6. Conector oblíquo.")
component("Saida","XJ2","54 V",295,195,6,-1.5,"left","Fotos 5 e 6. Conector reto.")
note(265,203,"Oblíquo",1.6,muted,"")
note(295,203,"Reto",1.6,muted,"")
info(259,208,"Quatro contatos por chicote.",
    "Pinagem e correntes em aberto.")
line((11,219),(320,219),c=navy,w=.48)
note(11,224,"Uso documental   /   Não fabricar nem energizar com base neste desenho.",1.96,amber,"left",True)
note(320,224,"Os grupos de cobre são locais. Sem continuidade verificada.     •     01 / 01",1.6,muted,"right")

libtext="\n".join(data[0] for data in library.values())
source=f'''(kicad_sch (version 20250114) (generator "levantamento") (uuid {uuid("root")})
  (paper "A3")
  (title_block (title "Dream Router UDR | Fonte interna | levantamento parcial") (rev "{REV}"))
  (lib_symbols {libtext})
  {chr(10).join(items)}
  (sheet_instances (path "/" (page "1"))) (embedded_fonts no))
'''
source = "\n".join(line.rstrip() for line in source.splitlines()) + "\n"
(BASE/(NAME+".kicad_sch")).write_text(source,encoding="utf-8")
(BASE/"Levantamento.kicad_sym").write_text(
    '(kicad_symbol_lib (version 20241209) (generator "levantamento")\n'
    +libtext.replace('"Levantamento:','"')+'\n)\n',encoding="utf-8")
(BASE/"sym-lib-table").write_text(
    '(sym_lib_table (version 7) (lib (name "Levantamento") (type "KiCad") '
    '(uri "${KIPRJMOD}/Levantamento.kicad_sym") (options "") (descr "Blocos para estudo fotográfico")))\n',encoding="utf-8")
print(f"{len(parts)} símbolos")
