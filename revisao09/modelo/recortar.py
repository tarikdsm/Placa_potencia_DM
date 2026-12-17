"""Uma prancha vetorial por circuito, com índice e sem depender do KiCad."""
import pymupdf as pdf
import re
from placa import PCB,NOME
from pathlib import Path
source=pdf.open(PCB/(NOME+'.pdf'))
titles=re.findall(r"area\(\d,'([^']+)',",Path(__file__).with_name('folhas.py').read_text())
doc=pdf.open()
toc=[]
assert len(titles)==6 and len(source)==1
for i,title in enumerate(titles):
    mx=1.27*72/25.4
    x=9+327*(i%2)-4
    y=8+153*(i//2)-4
    clip=pdf.Rect(x*mx,y*mx,(x+325)*mx,(y+151)*mx)
    page=doc.new_page(width=clip.width,height=clip.height)
    page.show_pdf_page(page.rect,source,0,clip=clip)
    toc.append([1,f'0{i+1}   {title}',i+1])
doc.set_toc(toc)
doc.set_metadata(dict(title='UDR | Fonte interna 11-03259-07 • 6 circuitos',subject='R09 • Reconstrução por fotografia. Não fabricar.'))
doc.save(PCB/'Circuitos.pdf',deflate=True,garbage=4,no_new_id=True)
print(len(doc),'circuitos individuais • Circuitos.pdf')
