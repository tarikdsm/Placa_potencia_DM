'use strict';
const $=id=>document.getElementById(id),all=q=>[...document.querySelectorAll(q)];
const esc=a=>String(a).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ico=n=>'<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+D.icons[n]+'</svg>';
all('[data-i]').forEach(el=>el.innerHTML=ico(el.dataset.i));
const pad=n=>String(n).padStart(2,'0'),face=f=>f==='F'?'Frente':'Verso',mm=x=>x.toFixed(1).replace('.',',');
const indexed=list=>Object.fromEntries(list.map(p=>[p.id,p])),parts=indexed(D.parts),pins=indexed(D.pins);
const fios=D.pins.filter(p=>p.wire);
const nomeFio=w=>w.color+' · saída '+w.side;
const areas=D.areas.map((v,i)=>({...v,key:'@'+v.id,num:pad(i+1)})),areaOf={};
for(const a of areas)for(const p of a.refs)areaOf[p]=a;
const networks=D.nets.map((pads,i)=>({key:'N'+pad(i+1),pads,refs:pads.map(p=>p.split('.')[0])}));
const links=D.links.map((l,i)=>({...l,key:'H'+pad(i+1),refs:[l.a,l.b]}));
const getKey=list=>Object.fromEntries(list.map(p=>[p.key,p]));
const groups=getKey(areas),nets=getKey(networks),hyp=getKey(links),relations=[...networks,...links];
const noteKey='udr.11-03259-07.v1';
let book={notes:{},done:{}},saved=true;
try{const b=JSON.parse(localStorage.getItem(noteKey));if(b?.notes&&b?.done)book=b}catch{saved=false}
const priority=['','Crítica','Importante','Detalhe'];
const ui={tab:'gaps',layer:'gaps',sel:'',labels:false,filter:'all',point:null};
const refButton=(k,title=k)=>`<button class="ref ${ui.sel===k?'active':''}" data-pick="${k}">${esc(title)}</button>`;
const refs=list=>'<div class="row">'+list.map(r=>refButton(r)).join('')+'</div>';
const action=(key,icon,text,cls='btn')=>`<button class="${cls}" data-action="${key}">${ico(icon)}${text}</button>`;
const describe=(s)=>`<p>${esc(s)}</p>`,section=(s,t='')=>`<div class="subhead"><span>${s}</span>${t}</div>`;
const box=(name,s,ic='circle-dashed',c='warn')=>`<div class="block ${c}"><strong>${ico(ic)}${name}</strong>${describe(s)}</div>`;
const coord=(x,y)=>'X '+mm(x)+' · Y '+mm(y)+' mm';
const pointOf=k=>parts[k]?[parts[k].x,parts[k].y]:pins[k]?.pos||(/^(TR\d+)$/.test(k)?D.tracks[+k.slice(2)-1][0]:/^Furo/.test(k)?D.holes[+k.slice(4)-1].slice(0,2):ui.point?[ui.point.x,ui.point.y]:[50,37.5]);
const keySide=k=>parts[k]?.face||((pins[k]||/^TR\d+$/.test(k))?'B':null);
const trackId=i=>'TR'+(i+1);
const row=(k,badge,title,sub='',c='')=>`<button data-pick="${k}" class="entry ${c}"><span class="num">${badge}</span><span class="text"><b>${esc(title)}</b>${sub?'<small>'+esc(sub)+'</small>':''}</span>${ico('chevron-right')}</button>`;
const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[\s./-]/g,'');
const nearest=(x,y,f,n=4)=>D.parts.filter(p=>p.face===f).sort((a,b)=>Math.hypot(a.x-x,a.y-y)-Math.hypot(b.x-x,b.y-y)).slice(0,n).map(p=>p.id);
const trackPts=k=>D.tracks[+k.slice(2)-1];
const tracksFor=(x,y,d=1.05)=>D.tracks.map((pts,i)=>pts.some(([a,b])=>Math.hypot(x-a,y-b)<d)?trackId(i):'').filter(Boolean);
const areaTitle={CH:'Chave',PWM:'Controle PWM',TR:'Transformador',BR:'Ponte',RET:'Retificação',FB:'Realimentação',BST:'Elevador',IO:'Saídas',CTL:'Controle PoE',CA:'Entrada CA',RC:'Proteção',F22:'Filtro',SEN:'Medição',AJ:'Ajustes',F54:'Filtro PoE',SM:'Passivos',OP:'Opções'};
const partName=id=>parts[id]?(parts[id].kind==='empty'?'Posição livre':areaOf[id].title):pins[id]?.wire?.name||(pins[id]?'Ponto de solda':/^TR\d+$/.test(id)?'Trilha aparente':'Furo de fixação');
const label=k=>groups[k]?.title||nets[k]?.pads.join(' · ')||hyp[k]?.label||(parts[k]?.desc)||partName(k);
const gapRow=a=>row(a.key,book.done[a.key]?ico('check'):a.num,a.title,priority[a.priority]+'  ·  '+a.refs.slice(0,3).join('  ')+(a.refs.length>3?'  +'+(a.refs.length-3):''),'p'+a.priority+(book.done[a.key]?' done':''));
const filterArea=a=>ui.filter==='all'||(ui.filter==='critical'?a.priority===1:ui.filter==='done'?!!book.done[a.key]:!book.done[a.key]);
const relRow=r=>r.pads?row(r.key,r.key,r.pads.join(' · '),'Cobre aparente','slim'):row(r.key,r.key,r.a+'  ↔  '+r.b,r.label,'slim');
const partRow=p=>row(p.id,p.id,p.desc,face(p.face)+'  ·  '+areaOf[p.id].title,'slim');
const shots=photos=>`<div class="shots">${[...new Set(photos)].map(k=>`<button data-photo="${k}" title="Ampliar ${k}"><img src="${fotos[k]}" alt="Foto ${k}"><span>${pad(k)}</span></button>`).join('')}</div>`;
function relatedPhotos(list){
 const a=list.flatMap(k=>parts[k]?.pics||[]);
 return [...new Set(a)].sort((a,b)=>a[0]==='M'&&b[0]!=='M'?-1:b[0]==='M'&&a[0]!=='M'?1:Number(b)-Number(a))
}
const back=()=>`<div class="back">${action('back','arrow-left',historyList.length?'Voltar à ficha anterior':({gaps:'Todas as pendências',parts:'Todas as posições',nets:'Todas as ligações'})[ui.tab],'')}<button title="Fechar detalhe" data-action="dismiss">${ico('x')}</button></div>`;
const filter=opts=>'<div class="row filter">'+opts.map(([k,t])=>`<button class="${ui.filter===k?'on':''}" data-filter="${k}">${t}</button>`).join('')+'</div>';
const doneCount=()=>areas.filter(a=>book.done[a.key]).length;
const remaining=()=>areas.length-doneCount();
function persist(){
 try{localStorage.setItem(noteKey,JSON.stringify(book));saved=true}catch{saved=false}
 $('nGaps').textContent=remaining();
 $('dots').textContent=Object.keys(book.notes).length||'';
 if($('saveState'))$('saveState').textContent=saved?'Neste navegador':'Só nesta sessão. Exporte o caderno.'
}
const textNote=k=>`<div class="subhead">Anotação · ${esc(k.replace(/^@/,''))}<small id="saveState">${saved?'Neste navegador':'Só nesta sessão. Exporte o caderno.'}</small></div><textarea id="note" aria-label="Anotação" placeholder="Registre a leitura, a origem e o que ainda falta.">${esc(book.notes[k]||'')}</textarea>`;
function lists(){
 if(ui.tab==='gaps'){
   const crit=areas.filter(a=>a.priority===1&&!book.done[a.key]).length;
   return `<div class="row between"><h2>O que falta mapear</h2><span class="mono warm">${doneCount()}/${areas.length}</span></div>
   <div style="display:flex;gap:3px;margin:15px 0 9px">${areas.map(a=>`<div style="flex:1;height:4px;border-radius:3px;background:${book.done[a.key]?'#67dbbb':a.priority===1?'#c68c4c':'#354552'}"></div>`).join('')}</div>
   <div class="note">${doneCount()} de ${areas.length} áreas revisadas<span class="warm">${crit} críticas em aberto</span></div>
   <p class="lead">Escolha uma área para localizar as peças e ver quais dados faltam no esquema.</p>`+
   filter([['all','Todas'],['critical','Críticas'],['open','Em aberto'],['done','Revisadas']])+
   (areas.filter(filterArea).map(gapRow).join('')||describe('Nenhuma área neste filtro.'))
 }
 if(ui.tab==='parts'){
   const rows=D.parts.filter(p=>ui.filter==='all'||p.face===ui.filter||ui.filter==='empty'&&p.kind==='empty');
   return '<h2>Posições da placa</h2><p class="lead">26 na frente e 87 no verso. Os nomes iniciados por X são referências locais.</p>'+filter([['all','Todas'],['F','Frente'],['B','Verso'],['empty','Livres']])+rows.map(partRow).join('')
 }
 let text='<h2>Ligações e pistas</h2><p class="lead">As curvas unem referências de forma esquemática. As trilhas observadas acompanham a superfície do verso.</p>'+filter([['all','17 redes'],['links','45 hipóteses'],['tracks','31 trilhas'],['pins','42 soldas']]);
 if(ui.filter==='pins')return text+D.pins.map(p=>rowPin(p.id)).join('');
 if(ui.filter==='tracks')return text+D.tracks.map((pts,i)=>row(trackId(i),'T'+pad(i+1),coord(...pts[0]),'Até '+coord(...pts.at(-1)),'slim')).join('');
 return text+(ui.filter==='links'?describe('Linhas lilás tracejadas indicam relações funcionais propostas, inclusive transferências isoladas.')+links.map(relRow).join(''):describe('N01 a N17 são grupos locais de dois ou mais terminais. A numeração do esquema é provisória.')+networks.map(relRow).join(''))
}
const source={
 PU1:['Ficha LM5121 · TI','https://www.ti.com/lit/ds/symlink/lm5121.pdf#page=3'],
 U7:['TL432AI · TI','https://www.ti.com/lit/ds/symlink/tl431.pdf#page=44'],
 U8:['LTV-1008 · Lite-On','https://uploadcdn.oneyac.com/attachments/files/brand_pdf/lite-on/6E/1F/LTV-10XX-G_series__Rev.K.pdf#page=3'],
 PQ16:['MTB030N10RH8 · CYStek','https://ftp01.cystekec.com/MTB030N10RH8.pdf#page=10'],
 PQ9:['KWD011N10RH8 · Kingwell','https://www.kingwell-tw.com.tw/fileauth.php?file=upload%2Fcategory%2F174643709952.pdf&filename=KWD011N10RH8_DFN5x6_KW.pdf#page=9'],
 XF1:['Série 392 · Littelfuse','https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/axial-radial-thru-hole-fuses/te5-fuses/392'],
 XBR1:['GBL406 · Diodes','https://www.diodes.com/datasheet/download/GBL406-GBL408.pdf#page=4'],
 D11:['Exemplo de DX · Good-Ark','https://www.goodark.com/specification/SMBJ10A%20thru%20SMBJ220CA.pdf#page=2']
};
source.PQ17=source.PQ16;
function termInfo(k){
 const labels={
   PU1:'DS|DG|CSN|CSP|VIN|UVLO|SS|SYNCIN/RT|AGND|FB|COMP|SLOPE|MODE|RES|PGND|LO|VCC|SW|HO|BST|Pad exposto',
   U4:Array(10).fill('Função desconhecida').join('|'),U8:'Ânodo|Cátodo|Emissor|Coletor',U7:'REF|Cátodo|Ânodo',
   XBR1:'Extremo · polaridade a confirmar|Central · CA provável|Central · CA provável|Extremo · polaridade a confirmar'
 };
 const mos='Fonte|Fonte|Fonte|Porta|Dreno|Dreno|Dreno|Dreno';
 const text=labels[k]||(/^PQ/.test(k)?mos:['J3','XJ2'] .includes(k)?Array(4).fill('Via sem função confirmada').join('|'):k==='XQ1'?'Em aberto|Em aberto|Em aberto':'');
 const link=source[k]?`<a href="${esc(source[k][1])}" target="_blank" rel="noreferrer">${source[k][0]} ↗</a>`:'';
 if(!text)return link?section('Referência online')+link:'';
 const list=text.split('|').map((s,i)=>{
   const targets=k==='PU1'?links.filter(l=>l.a==='PU1'&&l.label.startsWith('Pino '+(i+1)+' ·')).map(l=>refButton(l.key,l.b+' ?')).join(' '):'';
   return `<tr><td>${i===20?'EP':i+1}</td><td>${s}</td><td>${targets||'—'}</td></tr>`
 }).join('');
 return `<details><summary>Terminais · ${text.split('|').length} registros</summary><p>${k==='PU1'?'Funções do LM5121. Os destinos são hipóteses.':labels[k]&&!['U7','U8'].includes(k)?'Índices locais sem ordem física verificada.':'Pinagem do modelo candidato. A correspondência com a placa está em aberto.'}</p><table>${list}</table>${link}</details>`
}
function connected(k){
 const local=networks.filter(r=>r.refs.includes(k)),other=links.filter(r=>r.refs.includes(k));
 return section('Redes locais',local.length)+ (local.map(relRow).join('')||describe('Sem grupo de cobre atribuído no esquema.'))+
 section('Ligações hipotéticas',other.length)+(other.map(relRow).join('')||describe('Sem destino funcional mapeado.'))
}
function nearGaps(x,y,f){
 const ids=[...new Set(nearest(x,y,f,5).map(r=>areaOf[r]))].slice(0,2);
 return section('Pendências próximas')+ids.map(gapRow).join('')
}
function summaryLinks(k){
 const counts=[networks,links].map(list=>list.filter(r=>r.refs.includes(k)).length);
 return `<button class="linkcount" data-action="connections"><span class="teal">${counts[0]} ${counts[0]===1?'rede local':'redes locais'}</span><span class="purple">${counts[1]} ${counts[1]===1?'hipótese':'hipóteses'}</span>${ico('chevron-right')}</button>`
}
function detail(k){
 const a=groups[k],p=parts[k],n=nets[k],l=hyp[k],pin=pins[k];
 if(a){
   const h=areaOf[a.focus],photos=relatedPhotos(a.refs);
   return `<div class="row between"><span class="eyebrow warm">Área ${a.num} · ${priority[a.priority]}</span>${refButton(a.focus)}</div><h2 style="margin-top:10px">${esc(a.title)}</h2>`+
    box('O que falta',a.need)+section('Evidência necessária')+describe(a.how)+section('Localizar uma posição',a.refs.length)+refs(a.refs)+
    section('Fotos desta área')+shots(photos)+`<label class="check"><input type="checkbox" id="done" ${book.done[k]?'checked':''}>Marcar área como revisada</label><small>A revisão registra seu progresso. A continuidade permanece sem verificação.</small>`+textNote(k)
 }
 if(p){
   const t=D.individual[k];
   return `<div class="row between"><strong class="partid">${k}</strong><span class="eyebrow">${face(p.face)} · ${p.kind==='empty'?'Livre':'Posição'}</span></div><div class="desc">${esc(p.desc)}</div>`+describe(t.role)+box('O que falta',t.need)+
   `<div class="row">${action('focus','focus','Enquadrar')}${action('opp','flip-horizontal','Face oposta')}</div>`+
   (k==='T1'?section('Fios de T1 · soldas no verso')+describe('Correspondências confirmadas pelo proprietário. Selecione uma solda para localizá-la.')+fios.map(p=>rowPin(p.id)).join(''):'')+
   summaryLinks(k)+section('Área de investigação')+gapRow(areaOf[k])+section('Evidências fotográficas')+shots(relatedPhotos([k]))+
   termInfo(k)+'<div id="linksheet">'+connected(k)+'</div>'+section('Centro aproximado · origem na frente')+`<div class="mono">${coord(p.x,p.y)}<br>Corpo ≈ ${mm(p.w)} × ${mm(p.h)} mm</div>`+textNote(k)
 }
 if(n||l){
   const row=n||l,photos=relatedPhotos(row.refs);
   return `<span class="eyebrow ${n?'teal':'purple'}">${k} · ${n?'Rede local inferida':'Hipótese funcional'}</span><h2 style="margin:10px 0">${row.refs.join(n?' · ':' ↔ ')}</h2>`+
   (n?describe('O cobre parece unir estes terminais nas fotos. Os números são locais ao esquema.')+section('Terminais do esquema')+`<div class="row">${n.pads.map(a=>refButton(a.split('.')[0],a)).join('')}</div>`:describe(l.label)+section('Posições')+refs(l.refs))+
   box('Limite da evidência',n?'Falta confirmar a continuidade, os trechos sob as peças e eventuais derivações.':'O traço liga funções propostas. Não estabelece caminho físico, potencial comum ou continuidade.')+
   section('Em cada face')+row.refs.map(r=>parts[r]?partRow(parts[r]):rowPin(r)).join('')+section('Fotos relacionadas')+shots(photos.length?photos:['7','22','23'])+textNote(k)
 }
 if(pin){
   const [x,y]=pin.pos,ts=tracksFor(x,y),spec=pin.bridge?'Um dos quatro pontos atribuídos à provável ponte XBR1. A ordem e a polaridade não foram verificadas.':/^XS/.test(k)?'Solda da fileira visível junto a T1. As três soldas do componente XQ1 ficam sob a gota azul.':'Identificador local de uma solda observada no verso. A atribuição ao componente frontal precisa de confirmação.';
   const w=pin.wire;
   const origem=w?describe(nomeFio(w)+' do transformador T1. Solda confirmada pelo proprietário. A função do enrolamento permanece em aberto.')+refButton('T1','Ver T1 na frente'):box('Identificação',spec);
   return `<h2>${w?w.name:'Solda'} · ${k}</h2><div class="mono teal">${coord(x,y)}</div>`+origem+section('Trilhas com extremo próximo')+(ts.length?refs(ts):describe('Não há trilha mapeada até esta solda.'))+(w?'':section('Na frente, por proximidade')+refs(nearest(x,y,'F',3)))+connected(k)+shots(w?[w.photo,'2','7','3']:['7','15',pin.bridge?'23':'22'])+textNote(k)
 }
 if(/^TR\d+$/.test(k)){
   const pts=trackPts(k);
   let txt=`<h2>Trilha ${pad(+k.slice(2))}</h2><small>Verso · Registro da foto 07</small>`+box('Falta fechar as extremidades','Este traço acompanha o eixo visível do cobre. Proximidade de uma solda ou de uma peça não comprova contato.');
   for(const [i,[x,y]] of [pts[0],pts.at(-1)].entries()){
     const near=D.pins.filter(p=>Math.hypot(p.pos[0]-x,p.pos[1]-y)<1.1).map(p=>p.id);
     txt+=section('Extremo '+(i?'B':'A'))+`<div class="mono">${coord(x,y)}</div>`+section('Pontos próximos')+refs([...near,...tracksFor(x,y).filter(id=>id!==k),...nearest(x,y,'B',2)])
   }
   return txt+nearGaps(...pts[0],'B')+section('Evidências')+shots(['7','15','9','22','23'])+textNote(k)
 }
 const [x,y]=pointOf(k),f=k.startsWith('xy-')?k.split('-')[1]:viewer.side();
 return `<h2>${k.startsWith('Furo')?'Furo de fixação '+k.slice(4):'Ponto da placa'}</h2><div class="mono teal">${face(f)} · ${coord(x,y)}</div>`+
 box('Sem identificação elétrica','A origem das coordenadas fica no canto superior esquerdo da frente. Vizinhança e alinhamento entre faces não comprovam nenhuma ligação.')+
 nearGaps(x,y,f)+section('Frente próxima')+refs(nearest(x,y,'F'))+section('Verso próximo')+refs(nearest(x,y,'B'))+section('Fotos gerais')+shots(['1','7','15'])+textNote(k)
}
function rowPin(k){
 const {wire,bridge,pos}=pins[k];
 return row(k,k,wire?wire.name:bridge?'Região da ponte':'Solda observada',wire?nomeFio(wire):coord(...pos),'slim')
}

let viewer,historyList=[],listTop=0;
function updatePanel(top=0){
 $('panel').innerHTML=ui.sel?back()+detail(ui.sel):lists();
 $('panel').scrollTop=top;
 for(const t of all('[data-tab]')){t.classList.toggle('on',ui.tab===t.dataset.tab);t.setAttribute('aria-pressed',String(ui.tab===t.dataset.tab))}
 if($('note'))$('note').oninput=e=>{
   if(e.target.value.trim())book.notes[ui.sel]=e.target.value;else delete book.notes[ui.sel];persist()
 };
 if($('done'))$('done').onchange=e=>{
   if(e.target.checked)book.done[ui.sel]=true;else delete book.done[ui.sel];
   persist();viewer.render()
 }
}
const actors=k=>groups[k]?.refs||nets[k]?.refs||hyp[k]?.refs||(parts[k]||pins[k]?[k]:[]);
function select(k,fly=true,push=true){
 if(ui.sel!==k&&push){
   if(!ui.sel)listTop=$('panel').scrollTop;
   else historyList.push({key:ui.sel,top:$('panel').scrollTop,tab:ui.tab,filter:ui.filter});
 }
 if(k.startsWith('xy-')){
   const [,f,x,y]=k.split('-');ui.point={face:f,x:x/10,y:y/10}
 }
 ui.sel=k;
 if(k&&$('layout').classList.contains('wide'))$('layout').classList.remove('wide');
 const a=groups[k],ids=actors(k);
 const focus=a?.focus||k;
 if(fly){
   if(a||parts[k]||pins[k]){
     const f=keySide(focus);
     const p=parts[focus];
     viewer.orient(f);
     viewer.focus(focus,a?1.35:p?.w>18?1.7:p?.w>8?2.2:3.15,f)
   }else if(hyp[k]||nets[k]){
     const opposite=ids.some(id=>keySide(id)!==keySide(ids[0]));
     viewer.orient(opposite?'E':keySide(ids[0]));
     ui.layer=nets[k]?'nets':'links'
   }else if(/^TR\d+$/.test(k))viewer.orient('B');
   else if(k.startsWith('xy-'))viewer.orient(ui.point.face)
 }
 if(a){
   if(ui.tab!=='gaps'){ui.tab='gaps';ui.filter='all'}
   ui.layer='gaps'
 }else if(parts[k]||pins[k])ui.layer='both';
 else if(nets[k]||hyp[k]){ui.tab='nets';ui.filter=nets[k]?'all':'links';ui.layer=nets[k]?'nets':'links'}
 else if(/^TR\d+$/.test(k)){ui.tab='nets';ui.filter='tracks';ui.layer=''}
 else ui.layer='';
 viewer.glow(ids,a?0xb66f12:0x16886f);
 updatePanel(k?0:listTop);
 $('matches').hidden=true;$('search').value='';
}
function tab(name,flt='all',reset=true){
 $('overlay').replaceChildren();$('tags').replaceChildren();
 ui.tab=name;ui.filter=flt;ui.sel='';historyList=[];listTop=0;
 ui.layer=name==='gaps'?'gaps':name==='nets'?(flt==='links'?'links':flt==='all'?'nets':''):'';
 ui.labels=name==='parts';
 if(reset&&name==='nets')viewer.orient(flt==='links'?'3D':'B');
 if(reset&&name==='parts'&&['F','B'].includes(flt))viewer.orient(flt);
 if(reset&&name==='gaps')viewer.fit();
 viewer.glow([]);updatePanel()
}
function toggleLayer(name){
 if((parts[ui.sel]||pins[ui.sel])&&name!=='gaps'){
   ui.layer=ui.layer===name?'both':name;viewer.render();return
 }
 if(ui.layer===name&&!ui.sel){ui.layer='';viewer.render();return}
 if(name==='gaps')tab('gaps');else tab('nets',name==='links'?'links':'all')
}
function clickAt(h){
 if(!h){if(ui.sel)dismiss(false);return}
 if(h.id==='board'){
   ui.point=h;select('xy-'+h.face+'-'+Math.round(h.x*10)+'-'+Math.round(h.y*10),false);
 }else select(h.id,!!pins[h.id]?.wire)
}
function tip(h,x,y){
 const tip=$('tip');if(!h){tip.hidden=true;return}
 tip.innerHTML=h.id==='board'?coord(h.x,h.y):'<strong>'+h.id+'</strong> · '+esc(label(h.id));
 tip.hidden=false;tip.style.left=Math.max(5,Math.min(x+15,$('map').clientWidth-tip.offsetWidth-6))+'px';
 tip.style.top=(y>65?y-tip.offsetHeight-12:y+18)+'px'
}
const orange='#ffb45e',mint='#77f7d1',purple='#cab4ff',white='#cee3f2';
function overlay(v){
 const {W,H,side,project,onBoard,explode}=v;
 $('starter').hidden=true;
 $('statusLeft').textContent=face(side).toUpperCase()+'  /  '+(v.cpu?'CPU':'WEBGL')+'  ·  '+Math.round(v.zoom*100)+'%';
 $('statusRight').textContent=ui.layer==='both'?'Curvas esquemáticas  ·  ↕ face oposta':ui.layer==='links'?'Funções propostas · sem continuidade':ui.layer==='nets'?'Vínculos esquemáticos · cobre aparente':'≈ 100 × 75 mm  ·  Escala estimada';
 for(const el of all('[data-view],[data-layer],#toggleRefs')){
   const on=el.dataset.view?el.dataset.view===v.view:el.dataset.layer?el.dataset.layer===ui.layer||ui.layer==='both'&&el.dataset.layer!=='gaps':ui.labels;
   el.classList.toggle('on',on);el.setAttribute('aria-pressed',String(on))
 }
 const selected=ui.sel,a=groups[selected],rel=nets[selected]||hyp[selected],ids=actors(selected),narrow=W<670||H<480;
 const tags=[],lines=[],taken=[],clip=p=>p[0]>=0&&p[0]<W&&p[1]>=0&&p[1]<H;
 function dot([x,y],color,r=4){
   lines.push(`<circle cx="${x}" cy="${y}" r="${r+3}" fill="${color}" fill-opacity=".14" stroke="${color}" stroke-width="1.3"/><circle cx="${x}" cy="${y}" r="${r}" fill="${color}" stroke="#142831" stroke-width="1.4"/>`)
 }
 function addTag(key,[x,y],text,color,caption='',force=false,far=0){
   if(!clip([x,y])||v.active)return;
   if(narrow)caption='';
   const w=12+7.4*text.length+(caption?caption.length*6.8+14:4),r=w/2,h=caption?18:14;
   const side=x<W*.5?-1:1;let p=null;
   for(const delta of [0,-35,35,-70,70,-105,105,-140,140]){
     for(const dir of [side,-side]){
       const sx=far?(dir===1?Math.min(W-r-19,x+Math.min(W*.22,175)):Math.max(r+19,x-Math.min(W*.22,175))):x+dir*(r+17);
       const upper=far&&!narrow&&v.view==='3D'&&['@BST','@IO'].includes(key);
       const sy=y+delta+(upper?-Math.min(146,H*.18):far?(y<H/2?-36:30):-18);
       if(sy<h+9||sy>H-h-(narrow?48:73)||sx<r+6||sx>W-r-6||(sx>W-r-66&&sy<254)||(sx<r+346&&sy<76))continue;
       if(taken.some(([u,t,b,l])=>Math.abs(sx-u)<r+b+7&&Math.abs(sy-t)<h+l+3))continue;
       if(!force&&Math.abs(delta)>(far?72:35))continue;
       p=[sx,sy];break
     }
     if(p)break
   }
   if(!p)return;
   const [u,t]=p;taken.push([u,t,r,h]);
   const dest=u> x?u-r+3:u+r-3;
   lines.push(`<polyline points="${x},${y} ${x+(dest-x)*.6},${t} ${dest},${t}" fill="none" stroke="#0b1418" stroke-width="2.8" opacity=".7"/><polyline points="${x},${y} ${x+(dest-x)*.6},${t} ${dest},${t}" fill="none" stroke="${color}" stroke-width="1.2"/>`);
   dot([x,y],color,far?4:2.7);
   tags.push(`<button data-pick="${key}" title="${esc(label(key))}" style="--tone:${color};left:${u}px;top:${t}px" class="callout ${caption?'':'min'} ${selected===key?'active':''}">${text}${caption?'<small>'+esc(caption)+'</small>':''}</button>`)
 }
 function path(key,d,color,width,dash=false,alpha=1){
   lines.push(`<path d="${d}" stroke="#07131c" opacity="${alpha*.75}" stroke-width="${width+2}" fill="none" ${dash?'stroke-dasharray="6 5"':''}/><path d="${d}" fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round" opacity="${alpha}" stroke-width="${width}" ${dash?'stroke-dasharray="6 5"':''}/><path class="hit" data-pick="${key}" d="${d}" stroke-width="${Math.max(width+3,7)}" stroke="transparent" fill="none"><title>${key} · ${esc(label(key))}</title></path>`);
 }
 if(side==='B'&&(ui.filter==='tracks'||/^TR\d+$/.test(selected))){
   D.tracks.forEach((pts,i)=>{
     const key=trackId(i),picked=selected===key;
     if(selected&&!picked&&ui.filter!=='tracks')return;
     const xyz=pts.map(p=>onBoard(...p,true));
     path(key,'M'+xyz.map(pair=>pair.join(',')).join(' L'),picked?orange:mint,picked?3.2:1.65,false,picked?1:.73);
     if(picked){dot(xyz[0],orange);dot(xyz.at(-1),orange)}
   })
 }
 if(ui.tab==='nets'&&ui.filter==='pins'&&side==='B'){
   for(const pin of D.pins)dot(project(pin.id),pin.id===selected?orange:mint,2.7)
 }
 if(ui.layer==='nets'||ui.layer==='links'||ui.layer==='both'||rel){
   let rs=rel?[rel]:ui.layer==='nets'?networks:ui.layer==='both'?relations:links;
   if(parts[selected]||pins[selected])rs=rs.filter(r=>r.refs.includes(selected));
   const marked=new Set();
   for(const r of rs){
     const clr=r.pads?mint:purple,show=!!rel||!!selected;
     if(!show&&!explode&&r.refs.every(id=>keySide(id)!==side))continue;
     const hidden=id=>!explode&&keySide(id)!==side;
     const points=r.refs.map(id=>hidden(id)?onBoard(...pointOf(id),side==='B'):project(id));
     const offset=(Number(r.key.slice(1))%2===0?-1:1)*Math.min(v.scale*.79,12);
     for(let j=1;j<points.length;j++){
       const [x,y]=points[j-1],[u,t]=points[j];
       const nx=(u+x)*.5+(t-y)*.12+offset,ny=(t+y)*.5-(u-x)*.12+offset;
       path(r.key,`M${x},${y} Q${nx},${ny} ${u},${t}`,clr,show?2.8:1.65,!r.pads,show?1:.76)
     }
     points.forEach((p,i)=>{
       const id=r.refs[i];if(marked.has(id)||id===selected)return;
       marked.add(id);dot(p,clr,show?4.5:2.7);
       if(show)addTag(id,p,(r.pads?r.pads[i]:id)+(hidden(id)?' ↕':''),clr,'',true)
     })
   }
 }
 if(!rel&&selected){
   for(const id of ids){
     const vis=keySide(id)===side||explode;
     if(a&&!vis)continue;
     const pos=vis?project(id):onBoard(...pointOf(id),side==='B');
     const clr=a?orange:mint;
     const titulo=pins[id]?.wire?.name||id;
     dot(pos,clr,4);addTag(id,pos,vis?titulo:titulo+' ↕',clr,'',true)
   }
   if(selected.startsWith('xy-')||selected.startsWith('Furo'))dot(onBoard(...pointOf(selected),side==='B'),mint,5);
 }else if(!selected&&ui.layer==='gaps'&&!ui.labels){
   const order=side==='F'?['CH','TR','BR','BST','IO','CA','RET','SEN','F54','PWM']:['PWM','CTL','FB','RET','RC','CH','SEN','OP','F54','AJ','F22','SM','BR','CA'];
   for(const k of order){
     const area=groups['@'+k],match=area.refs.filter(r=>keySide(r)===side);
     const id=match.includes(area.focus)&&clip(project(area.focus))?area.focus:match.find(r=>clip(project(r)));
     if(!id||!filterArea(area)||(book.done[area.key]&&ui.filter!=='done'))continue;
     const color=book.done[area.key]?mint:orange;
     const count=tags.length;
     if(count<(narrow?5:6)||v.zoom>=1.45)addTag(area.key,project(id),area.num,color,areaTitle[k],false,1);
     if(count===tags.length&&!v.active&&!narrow){
       const [x,y]=project(id);
       if(y<64||y>H-72||x<18||x>W-62||taken.some(([u,t,b,l])=>Math.abs(x-u)<b+14&&Math.abs(y-t)<l+14))continue;
       taken.push([x,y,13,13]);
       tags.push(`<button class="callout pin" data-pick="${area.key}" title="${esc(area.title)}" style="--tone:${color};left:${x}px;top:${y}px">${area.num}</button>`)
     }
   }
 }
 if(ui.labels){
   for(const p of D.parts){
     if(p.face!==side||ids.includes(p.id)||ui.tab==='parts'&&ui.filter==='empty'&&p.kind!=='empty')continue;
     addTag(p.id,project(p.id),p.id,white);
     if(tags.length>(narrow?11:25))break
   }
 }
 $('overlay').innerHTML=lines.join('');$('tags').innerHTML=tags.join('')
}
function dismiss(reset=true){
 const top=listTop;
 tab(ui.tab,ui.filter,reset);
 if(reset&&ui.tab==='parts')viewer.fit();
 $('panel').scrollTop=top
}
function goBack(){
 const prev=historyList.pop();if(!prev){dismiss();return}
 ui.tab=prev.tab;ui.filter=prev.filter;select(prev.key,true,false);
 $('panel').scrollTop=prev.top
}
let toastTimeout;
function toast(s){
 $('toast').textContent=s;$('toast').hidden=false;
 clearTimeout(toastTimeout);toastTimeout=setTimeout(()=>$('toast').hidden=true,3500)
}
function search(){
 const s=clean($('search').value),results=$('matches');
 const list=[...D.parts.map(p=>[p.id,p.desc,areaOf[p.id].title+' '+D.individual[p.id].role+' '+p.pics.join(' ')]),
   ...areas.map(a=>[a.key,a.title,a.need]),...relations.map(r=>[r.key,label(r.key),r.refs.join(' ')]),
   ...D.pins.map(p=>[p.id,p.wire?p.wire.name+' · '+nomeFio(p.wire):'Solda · '+coord(...p.pos),'']),...D.tracks.map((_,i)=>[trackId(i),'Trilha aparente '+(i+1),''])];
 const rank=k=>{
   const ids=[clean(k)];
   if(pins[k]?.wire)ids.push(clean(pins[k].wire.name));
   return ids.includes(s)?0:ids.some(id=>id.startsWith(s))?1:2
 };
 const filtered=list.filter(r=>clean(r.join(' ')).includes(s)).sort((a,b)=>rank(a[0])-rank(b[0]));
 results.innerHTML=filtered.map(([k,t])=>`<button data-pick="${k}"><b>${k}</b>${esc(t)}</button>`).join('')||'<div class="muted">Nenhuma ocorrência</div>';
 results.hidden=false;results.scrollTop=0
}
$('search').oninput=$('search').onfocus=search;
$('search').onkeydown=e=>{
 if(e.key==='Enter'||e.key==='ArrowDown'){e.preventDefault();const first=$('matches').querySelector('button');if(e.key==='Enter'){first?.click();$('search').blur()}else first?.focus()}
};
$('matches').onkeydown=e=>{if(['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();(e.key==='ArrowDown'?e.target.nextElementSibling:e.target.previousElementSibling)?.focus()}};

let photoList=[],shot='',mode='align',pdfURL;
function modal(title,body,large=false){
 $('modalTitle').textContent=title;$('modal').className=large?'large':'';$('content').innerHTML=body;
 if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0
}
function showPic(k){
 shot=k;const m=D.micro[k],align=m&&mode==='align';
 let style='';
 if(align){
   const [a,x,y,s]=m.view;
   style=`transform:rotate(${a}deg) scale(${s}) translate(-${x}%,-${y}%);filter:brightness(${({M02:1.5,M03:1.85,M05:1.6,M06:3.3,M13:1.9,M14:1.7})[k]||1})`
 }
 modal(m?k+' · '+m.text:'Foto '+pad(k)+' · '+(ui.sel||'Placa'),
 `<div class="photo ${align?'aligned':mode==='full'?'full':''}"><img alt="Imagem ${k}" src="${fotos[k]}" style="${style}"></div>
 <div class="row between">${action('prev','arrow-left','Anterior')}${action('mag','zoom-in',mode==='full'?'Ajustar':'Ampliar')}${m?action('raw','rotate-ccw',align?'Inteira':'Alinhar'):''}${action('next','arrow-right','Próxima')}</div>`,true)
}
function cycle(d){mode='align';showPic(photoList[(photoList.indexOf(shot)+d+photoList.length)%photoList.length])}
function download(name,content,mime){
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([content],{type:mime}));a.href=url;a.download=name;
 document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),10000)
}
function csv(){
 const data=[['Referência','Face','X mm','Y mm','Área','Prioridade','Área revisada','Descrição','Lacuna individual','Evidência necessária','Redes locais','Hipóteses','Fotos','Nota da posição','Nota da área']];
 for(const p of D.parts){
   const a=areaOf[p.id];data.push([p.id,face(p.face),mm(p.x),mm(p.y),a.title,priority[a.priority],book.done[a.key]?'sim':'não',p.desc,D.individual[p.id].need,a.how,
    networks.filter(r=>r.refs.includes(p.id)).map(r=>r.key+' '+r.pads.join(' ')).join(' | '),links.filter(r=>r.refs.includes(p.id)).map(r=>r.key+' '+r.a+' / '+r.b+' '+r.label).join(' | '),p.pics.join(', '),book.notes[p.id]||'',book.notes[a.key]||''])
 }
 const quote=v=>'"'+String(v).replace(/^[\s]*[+=@-]/,x=>"'"+x).replace(/"/g,'""')+'"';
 download('Pendencias-UDR.csv','\ufeff'+data.map(line=>line.map(quote).join(';')).join('\r\n'),'text/csv;charset=utf-8')
}
function notes(){
 const recs=Object.entries(book.notes);
 modal('Caderno da placa',`<p>${doneCount()} áreas revisadas · ${recs.length} anotações. ${saved?'Os registros ficam neste navegador.':'O armazenamento local não está disponível.'} Para levar os dados a outro computador ou trocar de arquivo, exporte o JSON e importe-o na outra sessão.</p>
 <div class="row" style="margin:16px 0">${action('json','download','Exportar JSON','btn primary')}${action('read','upload','Importar JSON')}${action('csv','file-down','Planilha CSV · 113 posições')}</div>
 <p>O CSV inclui as lacunas, as ligações e as notas de peças e áreas. O JSON também preserva as notas de trilhas, soldas e pontos livres.</p>
 ${section('Anotações')}${recs.map(([k,s])=>row(k,esc(k),s,'','slim')).join('')||box('Para começar','Selecione uma peça ou um ponto da placa. No fim da ficha, escreva o que encontrou.','pen-line','')}
 ${section('Áreas revisadas')}${areas.filter(a=>book.done[a.key]).map(gapRow).join('')||describe('Nenhuma área revisada ainda.')}`)
}
function valid(k){return !!(Object.hasOwn(parts,k)||Object.hasOwn(pins,k)||Object.hasOwn(groups,k)||Object.hasOwn(nets,k)||Object.hasOwn(hyp,k)||/^(?:TR(?:[1-9]|[12]\d|3[01])|Furo[1-4]|xy-[FB]-\d{1,4}-\d{1,3})$/.test(k))}
$('import').onchange=async e=>{
 const file=e.target.files[0];e.target.value='';if(!file)return;
 try{
   if(file.size>5000000)throw Error();
   const b=JSON.parse(await file.text());
   if(b.board!=='11-03259-07'||b.version!==1||!b.notes||!b.done||typeof b.notes!=='object'||typeof b.done!=='object')throw Error();
   const merged=structuredClone(book);
   for(const [k,s] of Object.entries(b.notes)){
     if(!valid(k)||typeof s!=='string')throw Error();
     const prev=merged.notes[k];
     merged.notes[k]=!prev?s:prev.includes(s)?prev:prev+'\n\n[Importação]\n'+s
   }
   for(const [k,checked] of Object.entries(b.done)){
     if(!Object.hasOwn(groups,k)||checked!==true)throw Error();merged.done[k]=true
   }
   book=merged;persist();updatePanel();viewer.render();notes()
 }catch{modal('Importação recusada',describe('Use o arquivo JSON exportado por este visualizador para a placa 11-03259-07. Nenhuma anotação foi substituída.'))}
};
function help(){
 modal('Como explorar a placa',`<div class="col">
 <p>Réplica documental da fonte do UniFi Dream Router com PoE, placa 11-03259-07. A escala de 100 × 75 mm é aproximada. Alturas, terminais, cores dos fios e cola são ilustrativos.</p>
 <h3>Localize a lacuna</h3><p>Os números âmbar correspondem à lista de pendências. Abra uma área para ver as peças das duas faces. Selecione a referência para consultar fotos, terminais, ligações e dados ausentes. As posições livres podem ser opções de montagem.</p>
 <h3>Leia as linhas</h3><p>As 31 trilhas claras no verso representam eixos visíveis na foto 07. As 42 soldas são pontos observados. Curvas verdes unem simbolicamente terminais das 17 redes inferidas. As 45 linhas lilás tracejadas indicam funções propostas. Um vínculo pode passar por uma face oculta ou representar transferência óptica ou magnética. A posição do traço na tela não representa o trajeto físico.</p>
 <p>Os identificadores S, TR, N e H são locais ao visualizador. XS2 a XS4 e XBA1 a XBA2 correspondem a marcadores no esquema. Os rótulos X são provisórios. Use “Face oposta” para comparar o mesmo ponto pelo outro lado.</p>
 <h3>Controles</h3><p>Arraste para girar. Use a roda do mouse ou dois dedos para aproximar. Arraste com Shift, botão direito ou dois dedos para mover. Dê dois cliques para aproximar uma peça. Atalhos disponíveis com o teclado fora de campos de texto.</p>
 <p class="mono">1 · 3D &nbsp; 2 · frente &nbsp; 3 · verso &nbsp; 4 · explodida<br>F · enquadrar &nbsp; R · rótulos &nbsp; / · buscar &nbsp; Esc · voltar</p>
 ${box('Risco elétrico','Mantenha a placa desconectada e evite tocar nos terminais ou remover a cobertura. Os capacitores podem reter carga. Este levantamento não serve para energização, fabricação nem diagnóstico definitivo.','shield-alert')}
 <h3>Fontes e funcionamento local</h3><p>23 fotos gerais, 14 micrografias Dino-Lite e esquema KiCad parcial da revisão 07. As fotos foram compactadas para consulta. Os links de fichas técnicas requerem internet. Nenhum dado é enviado automaticamente.</p>
 <div class="row">${action('album','images','37 fotos')}${action('pdf','file-text','Esquema PDF')}</div>
 <details><summary>Bibliotecas, fontes e licenças</summary>${$('credits').innerHTML}</details></div>`)
}
const actions={
 dismiss:()=>dismiss(),connections:()=>$('linksheet').scrollIntoView({block:'start'}),
 back:goBack,wide:()=>{$('layout').classList.toggle('wide')},labels:()=>{ui.labels=!ui.labels;viewer.render()},
 zoomIn:()=>viewer.zoomBy(1.28),zoomOut:()=>viewer.zoomBy(.78),fit:()=>viewer.fit(),
 focus:()=>viewer.focus(ui.sel,3,keySide(ui.sel)),opp:()=>{
   const other=keySide(ui.sel)==='B'?'F':'B';
   viewer.orient(viewer.side()===other?keySide(ui.sel):other);viewer.focus(ui.sel,2.5);
   toast(viewer.side()===other?'Projeção aproximada na face oposta':'Face da peça')
 },
 close:()=>$('modal').close(),notes,help,csv,
 pdf:()=>{
   if(!pdfURL)pdfURL=URL.createObjectURL(new Blob([Uint8Array.from(atob(pdf),c=>c.charCodeAt(0))],{type:'application/pdf'}));
   modal('Esquema parcial · revisão 07',`<iframe title="Esquema parcial" src="${pdfURL}#view=Fit"></iframe><div class="row between"><a href="${pdfURL}" target="_blank" rel="noopener">Abrir em outra aba ↗</a><a href="${pdfURL}" download="Fonte_DM.pdf">Baixar PDF</a></div>`,true)
 },
 album:()=>modal('Arquivo fotográfico',shots(Object.keys(fotos))),
 json:()=>download('Caderno-UDR.json',JSON.stringify({board:'11-03259-07',version:1,...book},null,2),'application/json'),
 read:()=>$('import').click(),next:()=>cycle(1),prev:()=>cycle(-1),
 mag:()=>{mode=mode==='full'?'normal':'full';showPic(shot)},raw:()=>{mode=mode==='align'?'normal':'align';showPic(shot)}
};
function camera(mode){
 viewer.orient(mode);
 if(!ui.sel&&ui.layer==='gaps')viewer.glow([])
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button,.hit[data-pick]'),d=btn?.dataset;
 if(!e.target.closest('#searchbox'))$('matches').hidden=true;
 if(!d)return;
 if(d.pick){
   if($('modal').open)$('modal').close();
   if(btn.closest('#matches')){ui.tab=groups[d.pick]?'gaps':parts[d.pick]?'parts':'nets';ui.filter=pins[d.pick]?'pins':/^TR/.test(d.pick)?'tracks':hyp[d.pick]?'links':'all';historyList=[];ui.sel='';ui.labels=false}
   if((btn.closest('#tags')&&parts[d.pick]?.face===viewer.side())||btn.closest('#overlay'))select(d.pick,false);else select(d.pick)
 }
 else if(d.tab)tab(d.tab);
 else if(d.view)camera(d.view);
 else if(d.layer)toggleLayer(d.layer);
 else if(d.filter)tab(ui.tab,d.filter);
 else if(d.photo){photoList=Array.from(btn.parentNode.querySelectorAll('[data-photo]'),b=>b.dataset.photo);mode='align';showPic(d.photo)}
 else if(d.action)actions[d.action]()
});
$('modal').onclick=e=>{if(e.target===$('modal'))$('modal').close()};
document.addEventListener('keydown',e=>{
 if($('modal').open){
   if($('content').querySelector('.photo')&&['ArrowRight','ArrowLeft'].includes(e.key)){cycle(e.key==='ArrowRight'?1:-1);e.preventDefault()}
   return
 }
 if(e.ctrlKey||e.altKey||e.metaKey)return;
 if(e.key==='Escape'){if(!$('matches').hidden){$('matches').hidden=true;$('search').blur()}else if(ui.sel)goBack();else if($('layout').classList.contains('wide'))actions.wide();return}
 if(['TEXTAREA','INPUT'].includes(e.target.tagName))return;
 const k=e.key.toLowerCase();
 if(k==='/'){$('search').focus();e.preventDefault()}
 else if(/^[1234]$/.test(k))camera(['3D','F','B','E'][Number(k)-1]);
 else if(k==='f')actions.fit();else if(k==='r')actions.labels();
 else if(k==='+'||k==='=')actions.zoomIn();else if(k==='-')actions.zoomOut();
 else if(e.target.id==='web'&&k.startsWith('arrow')){
   viewer.spin(k==='arrowleft'?-25:k==='arrowright'?25:0,k==='arrowup'?-25:k==='arrowdown'?25:0);e.preventDefault()
 }
});
function start(){
 try{
   viewer=criarCena(THREE,D,{draw:overlay,click:clickAt,tip});persist();updatePanel();
   const startKey=location.hash.slice(1).toUpperCase();
   const key=fios.find(p=>p.wire.name===startKey)?.id||startKey;
   if(valid(key))select(key);
 }catch(error){$('starter').textContent='Falha ao montar a placa. '+error.message;console.error(error)}
}
start();
