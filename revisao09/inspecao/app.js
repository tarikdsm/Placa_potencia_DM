/* Navegação e inspeção do acervo da revisão 09. O arquivo também funciona em file://. */
const $ = (id) => document.getElementById(id),
  lim = (v, a, b) => Math.max(a, Math.min(b, v));
const esc = (s) =>
  String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
const num = (n, dec = 2) =>
  (Number(n.toFixed(dec)) || 0).toLocaleString('pt-BR', { maximumFractionDigits: dec });
const ic = (k) =>
  `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${D.icones[k] || D.icones['info']}</svg>`;
const divisor = '<i class="risco"></i>';
const reducao = matchMedia('(prefers-reduced-motion: reduce)').matches;
const pecas = D.cad.parts,
  nomes = Object.keys(pecas);
const pinos = Object.fromEntries(
  Object.values(pecas).flatMap((c) =>
    c.pads.map((p) => [c.ref + '.' + p.num, { ...p, ref: c.ref, key: c.ref + '.' + p.num }]),
  ),
);
const pinInfo = (k) => pinos[k];
const redes = {};
for (const p of Object.values(pinos)) if (p.net) (redes[p.net] ??= []).push(p);
const pendentes = nomes
  .filter((n) => pecas[n].pads.some((p) => p.grade === '-'))
  .sort((a, b) => (pecas[b].status === 1) - (pecas[a].status === 1));
const porGrau = (g) => Object.values(pinos).filter((p) => p.grade === g).length;
const numCorpos = nomes.filter((k) => pecas[k].status === 1).length;
const semRede = porGrau('-');
const borda = D.pontos.find((v) => v.solda === '34');
const apodos = {
  T1: 'Transformador',
  J1: 'Entrada CA',
  PU1: 'Elevador',
  D6: 'Retificador',
  U4: 'Controle',
  U7: 'Referência',
  U8: 'Optoacoplador',
  XC1: 'Reserva',
  XC2: 'Reserva',
  J3: 'Saída de 22 V',
  XJ2: 'Saída de 54 V',
  XQ1: 'MOSFET provável',
  XBR1: 'Ponte provável',
  XF1: 'Fusível',
  C17: 'Disco azul',
  XG1: 'Resina',
  XL1: 'Filtro',
  XL2: 'Indutor',
  MOV1: 'Varistor',
};
const fios = {
  A: {
    id: 'T1_WHITE',
    nome: 'Branco',
    solda: 'S33',
    cor: '#f7f5ea',
    luz: '#d9f3ff',
    vetor: [-31.7, 17.5, 13.39],
    nota: 'Sai por cima. A coincide com a ponta clara do secundário na ficha. A ligação ao positivo de 22 V é inferida.',
  },
  B: {
    id: 'T1_BLACK',
    nome: 'Preto',
    solda: 'S32',
    cor: '#1b2730',
    luz: '#60b8ff',
    vetor: [-22.33, 17.05, 16.19],
    nota: 'Sai por cima. B corresponde à ponta com tubo preto. No modelo, D6 conduz no retorno do secundário.',
  },
  C: {
    id: 'T1_YELLOW',
    nome: 'Dourado',
    solda: 'S24',
    cor: '#efb638',
    luz: '#ffcd58',
    vetor: [-18, -16.34, 4.52],
    nota: 'Sai por baixo. A saída C da ficha é uma folha de cobre com largura de 6 mm. A atribuição ao fio dourado e a função de blindagem são prováveis.',
  },
};
const camadas = {
  N1: {
    nome: 'Primário · início',
    sigla: 'N1',
    curto: '16 espiras',
    cor: '#ffc26f',
    texto: 'De 3 a 4, com marca de fase no pino 3. São 16 espiras com dois condutores de 0,4 mm em paralelo.',
  },
  N2: {
    nome: 'Secundário',
    sigla: 'N2',
    curto: '4 espiras',
    cor: '#63eed2',
    texto:
      'Quatro espiras entre as pontas A e B. Dois condutores de 0,6 mm em paralelo. A ponta marcada é a do fio claro.',
  },
  N3: {
    nome: 'Primário · retorno',
    sigla: 'N3',
    curto: '15 espiras',
    cor: '#ffa96f',
    texto:
      'Do pino 4 ao pino 5. Junto de N1, forma 31 espiras em série. O pino 4 foi reduzido no transformador de referência.',
  },
  N4: {
    nome: 'Auxiliar',
    sigla: 'N4',
    curto: '3 espiras',
    cor: '#f595b5',
    texto:
      'Três espiras de 0,3 mm, do pino 2 ao pino 1. A fase e D9 são compatíveis com alimentação auxiliar no primário.',
  },
  folha: {
    nome: 'Folha de cobre',
    sigla: 'C',
    curto: '6 mm',
    cor: '#ffcf62',
    texto:
      'A ficha situa uma saída C na folha de cobre. A saída inferior dourada é compatível com essa ligação. O modelo propõe o retorno ao primário por S24.',
  },
  faixa: {
    nome: 'Fita externa',
    sigla: 'T1',
    curto: 'Fita',
    cor: '#f5d875',
    texto:
      'As fotos mostram o envoltório amarelo e a marcação ATQ27 / 455 / 2223 M. A distribuição interna usa a construção da peça de referência.',
  },
};
const modos = {
  placa: ['Placa 3D', 'box'],
  mapa: ['Trilhas', 'route'],
  t1: ['T1', 'layers'],
  curvas: ['Simulação', 'zap'],
};
const estadoInicial = () => ({
  modo: 'placa',
  vista: 'iso',
  ref: '',
  rede: '',
  pino: '',
  fio: '',
  marca: false,
  face: 'B',
  cabos: true,
  rotulos: true,
  abertos: false,
  traco: 'tudo',
  zonas: false,
  foto: 0.27,
  tomada: '7',
  abertura: 0.89,
  camada: 'N2',
  exp: 'carga',
  ensaio: 'degrau_nominal',
  filtro: 'todas',
});
let u = estadoInicial(),
  montagem,
  mapa,
  scope,
  acervoAtivo = [],
  fotoAtual = 0;
const display = (p) =>
  p.status === 0
    ? 'Ilha livre'
    : p.status === 3
      ? 'Cobertura de resina'
      : p.val === '-'
        ? 'A conferir'
        : p.val.replace(/(\d)u /g, '$1 µF ');
const fotoId = (x) => (x.startsWith('M') ? x : 'Foto ' + x.padStart(2, '0'));
const estado = (k) => D.cad.states[k];
function contemFoto(n, x, y) {
  const pts = D.alinhadas[n].borda;
  // Os recortes são polígonos convexos com orientação variável.
  const lados = pts.map(([a, b], i) => {
    const [c, d] = pts[(i + 1) % pts.length];
    return (c - a) * (y - b) - (d - b) * (x - a);
  });
  return lados.every((z) => z >= -1e-7) || lados.every((z) => z <= 1e-7);
}
const fotosSobre = (x, y) => Object.keys(D.alinhadas).filter((n) => contemFoto(n, x, y));
function comparar(p) {
  if (u.face !== 'B') return '';
  const ids = fotosSobre(p.x, p.y);
  return secao(
    'Fotos sobre a ilha',
    `<div class="registros">${ids
      .map(
        (n) =>
          `<button class="${n === u.tomada ? 'atual' : ''}" data-alinhar="${n}" title="${fotoId(n)} · alinhar com ${p.key}">${n.padStart(2, '0')}</button>`,
      )
      .join('')}</div>
    <p class="obs">Escolha uma tomada para aproximar a mesma ilha. A perspectiva foi corrigida no plano do cobre. Peças altas podem aparecer deslocadas.</p>`,
  );
}
function trocarFoto(n, centralizar = false) {
  if (!D.alinhadas[n]) return;
  u.tomada = n;
  if (centralizar) {
    u.foto = Math.max(0.72, u.foto);
    mapa.focar(u.ref);
    mapa.zoom = Math.max(mapa.zoom, 6);
  } else if (u.foto < 0.02) u.foto = 0.64;
  if ($('tomada')) $('tomada').value = n;
  if ($('foto07')) $('foto07').value = Math.round(u.foto * 100);
  for (const el of document.querySelectorAll('[data-alinhar]'))
    el.classList.toggle('atual', el.dataset.alinhar === n);
  mapa.pedir();
}
function alternarFoto() {
  if (u.modo !== 'mapa' || u.face !== 'B') return;
  if (u.traco === 'original') u.traco = u.anterior || 'tudo';
  else {
    u.anterior = u.traco;
    u.traco = 'original';
  }
  barras();
  mapa.pedir();
}
const faceDe = (p) => (p.face === 'F' ? 'Frente' : 'Verso');
const pesquisar = (s) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toUpperCase()
    .trim();
const bot = (id, titulo, ico = '', on = false, txt = '', cls = '') =>
  `<button data-acao="${id}" class="${on ? 'on ' : ''}${ico && !txt ? 'soico ' : ''}${cls}" title="${esc(titulo)}" aria-label="${esc(titulo)}">${ico ? ic(ico) : ''}${txt || (!ico ? titulo : '')}</button>`;
const acao = (id, t, icon = '', cls = '') => bot(id, t, icon, false, t, 'acao ' + cls);
const barra = (id, nome, valor, min = 0, max = 100) =>
  `<input type="range" id="${id}" aria-label="${nome}" title="${nome}" min="${min}" max="${max}" value="${valor}">`;
const select = (id, msg, opts, val, cls = '') =>
  `<select class="${cls}" title="${msg}" aria-label="${msg}" id="${id}">${Object.entries(opts)
    .map(([k, t]) => `<option value="${k}" ${k === val ? 'selected' : ''}>${esc(t)}</option>`)
    .join('')}</select>`;
const sinais = {
  '+': ['#d8f1e4', '#116450'],
  '~': ['#ddebfd', '#255488'],
  '?': ['#f9eacb', '#81510a'],
  '-': ['#ffe1d7', '#963a2c'],
};
const sinal = (k) =>
  `<i class="sinal" style="--bg:${sinais[k][0]};--fg:${sinais[k][1]}" title="${D.cad.grades[k]}">${k}</i>`;
const legenda = () =>
  `<div class="legenda">${Object.entries(D.cad.grades)
    .map(([k, t]) => `<span>${sinal(k)} ${t}</span>`)
    .join('')}</div>`;
const secao = (h, html, link = '') =>
  `<section class="secao"><div class="cab"><h3>${h}</h3>${link}</div>${html}</section>`;
const link = (id, t) => `<button class="texto" data-acao="${id}">${t} ${ic('chevron-right')}</button>`;
const titulo = (nome, t, sub = '', voltar = true) =>
  `<div class="eyebrow">${nome}${voltar ? bot('limpar', 'Voltar à visão geral', 'arrow-left', false, 'Voltar') : ''}</div><h1>${esc(t)}</h1>${sub ? '<div class="sub">' + esc(sub) + '</div>' : ''}`;
const dados = (arr) =>
  `<div class="dados">${arr.map(([valor, texto]) => `<span><b>${valor}</b>${texto}</span>`).join('')}</div>`;
const imagem = (id, full = false) =>
  `<button data-foto="${id}" title="${esc(D.micro[id] || fotoId(id))}"><img draggable="false" alt="${esc(fotoId(id))}" ${full ? 'loading="lazy"' : ''} src="${D.fotos[id]}"><b>${fotoId(id)}</b></button>`;
const minis = (f) => `<div class="mini">${f.map((id) => imagem(id)).join('')}</div>`;
function tooltip(text, x, y) {
  const f = $('flutua');
  f.innerHTML = text;
  if (!text) return;
  f.style.left = lim(x + 16, 5, $('janela').clientWidth - f.offsetWidth - 8) + 'px';
  f.style.top = (y > f.offsetHeight + 28 ? y - f.offsetHeight - 12 : y + 15) + 'px';
}
function gestos(el, evento) {
  const pontos = new Map();
  let d = 0,
    long = 0,
    mover = false;
  function distancia() {
    const [a, b] = Array.from(pontos.values());
    return Math.hypot(b.x - a.x, b.y - a.y);
  }
  function local(e) {
    const a = el.getBoundingClientRect();
    return { x: e.clientX - a.left, y: e.clientY - a.top };
  }
  el.addEventListener('contextmenu', (e) => e.preventDefault());
  el.addEventListener('pointerdown', (e) => {
    if (el.hidden) return;
    el.setPointerCapture(e.pointerId);
    pontos.set(e.pointerId, local(e));
    tooltip('');
    if (pontos.size === 1) {
      long = 0;
      mover = false;
    } else {
      mover = true;
      d = distancia();
    }
  });
  el.addEventListener('pointermove', (e) => {
    const p = local(e),
      prev = pontos.get(e.pointerId);
    if (!prev) {
      evento.apontar?.(p.x, p.y, e);
      return;
    }
    pontos.set(e.pointerId, p);
    const dx = p.x - prev.x,
      dy = p.y - prev.y;
    if (pontos.size > 1) {
      const nova = distancia(),
        [a, b] = Array.from(pontos.values());
      if (d > 0 && nova > 0) evento.zoom(nova / d, (a.x + b.x) * 0.5, (a.y + b.y) * 0.5);
      evento.mover(dx * 0.5, dy * 0.5, true);
      d = nova;
      return;
    }
    long += Math.hypot(dx, dy);
    if (long > 4) mover = true;
    if (mover) evento.mover(dx, dy, e.buttons !== 1 || e.shiftKey || e.altKey);
  });
  el.addEventListener('pointerup', (e) => {
    const p = local(e);
    if (!mover && pontos.size === 1 && e.button === 0 && pontos.has(e.pointerId))
      evento.selecionar?.(p.x, p.y);
    pontos.delete(e.pointerId);
  });
  for (const k of ['pointercancel', 'lostpointercapture'])
    el.addEventListener(k, (e) => pontos.delete(e.pointerId));
  el.addEventListener('pointerleave', () => tooltip(''));
  el.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault();
      const p = local(e);
      evento.zoom(Math.exp(-lim(e.deltaY * (e.deltaMode ? 15 : 1), -150, 150) * 0.00185), p.x, p.y);
    },
    { passive: false },
  );
}
function posicao(k, nota = '') {
  const p = pecas[k];
  return `<button class="fila" data-ref="${k}">
 <span class="sigla">${k}</span><span class="central">${esc(apodos[k] || display(p))}
 ${nota || apodos[k] ? '<small>' + esc(nota || display(p)) + '</small>' : ''}</span>
 <span class="chip">${faceDe(p)}</span>${ic('chevron-right')}</button>`;
}
function itemPino(p, naRede = false) {
  const pin = p.num,
    info = p.ref === 'T1' && fios[pin],
    classe = p.key === u.pino ? 'sel' : '';
  const rot = naRede ? p.key : p.net || 'Em aberto';
  return `<button class="fila pino ${classe}" data-pino="${p.key}" title="${esc(D.cad.grades[p.grade])}. Localizar ${p.key} no mapa">
  ${sinal(p.grade)}${naRede ? '' : `<span class="pin">${pin}</span>`}<span class="central">${rot}
  ${info ? `<small>${info.id}</small>` : p.name !== pin && p.name !== 'P' + pin ? `<small>${esc(p.name)}</small>` : ''}</span>
  <span class="chip">${p.spot || ''}</span>${ic(naRede ? 'crosshair' : 'chevron-right')}</button>`;
}
function caixaFios() {
  return secao(
    'Os três fios de T1',
    Object.entries(fios)
      .map(
        ([k, x]) => `<button class="fila ${k === u.fio ? 'sel' : ''}" data-fio="${k}">
 <i class="fio" style="--cor:${x.cor}"></i><span class="central">${x.nome}<small>${x.id}</small></span>
 <span class="sigla">${x.solda}</span>${ic('chevron-right')}</button>`,
      )
      .join(''),
    link('ver-t1', 'Ver camadas'),
  );
}
function inicioPainel() {
  if (u.modo === 'mapa') return painelMapa();
  return (
    titulo('Reconstrução · R09', 'Fonte do UDR', 'UniFi Dream Router · 11-03259-07', false) +
    dados([
      [numCorpos, 'componentes'],
      [Object.keys(pinos).length, 'terminais'],
      [Object.keys(redes).length, 'redes'],
    ]) +
    `<div class="horizontal">${acao('todas', nomes.length + ' posições', 'list-checks', 'viva')}${acao('abertos', semRede + ' em aberto', 'circle-dashed')}</div>` +
    caixaFios() +
    secao(
      'Caminho da energia',
      ['J1', 'XBR1', 'T1', 'D6', 'PU1', 'XJ2'].map((k) => posicao(k)).join(''),
      link('ver-curvas', 'Simular'),
    ) +
    secao(
      'Como navegar',
      '<p>Arraste para girar. Use a roda ou dois dedos para aproximar. Arraste com Shift para deslocar. Selecione uma peça para consultar os pinos e as fotos.</p>',
    )
  );
}
function painelMapa() {
  let txt = titulo(
    'Cobre proposto',
    'Mapa de trilhas',
    u.face === 'B' ? 'Verso · giro no eixo horizontal' : 'Frente · entrada à direita',
    false,
  );
  txt += dados([
    [D.rota.tracks.length, 'segmentos'],
    [D.rota.vias.length, 'vias'],
    [D.rota.planes.length, 'zonas'],
  ]);
  txt += `<div class="horizontal">${acao('todas', nomes.length + ' posições', 'list-checks', 'viva')}${acao('abertos', semRede + ' em aberto', 'circle-dashed')}</div>`;
  txt += secao(
    'Origem do percurso',
    trilhasLegenda() +
      `<p class="obs">Clique no traçado ou em uma ilha para seguir a rede. Use a roda para ampliar. No verso, escolha uma das 13 fotos alinhadas. A tecla F alterna entre o traçado e a foto.</p>`,
  );
  txt += secao(
    'Redes do modelo',
    Object.keys(redes)
      .sort()
      .map((r) => linhaRede(r))
      .join(''),
  );
  return txt;
}
function trilhasLegenda(trechos = D.rota.tracks) {
  const soma = (classe) => trechos.filter((t) => t[5] === classe).length;
  const lista = [
    ['#cb8521', soma('foto'), 'guiados pelas fotos', 'solid'],
    ['#11836e', soma('manual'), 'inferidos à mão', 'dashed'],
    ['#477fcd', soma('busca'), 'calculados por A*', 'dotted'],
  ];
  return (
    lista
      .map(
        ([
          color,
          n,
          descr,
          t,
        ]) => `<div style="display:flex;gap:11px;align-items:center;font-size:12px;line-height:2">
 <i style="width:29px;border-top:3px ${t} ${color}"></i><b>${n}</b> ${descr}</div>`,
      )
      .join('') +
    `<p class="obs">As linhas são uma proposta de ligação. A rota calculada procura espaço entre terminais definidos no modelo. A continuidade real é desconhecida.</p>`
  );
}
function linhaRede(k) {
  return `<button class="fila" data-rede="${k}">${ic('route')}<span class="central">${k}</span><span class="chip">${redes[k].length} pinos</span>${ic('chevron-right')}</button>`;
}
function painelAbertos() {
  const lista = pendentes.flatMap((k) =>
    pecas[k].pads.filter((p) => p.grade === '-').map((p) => pinos[k + '.' + p.num]),
  );
  const emCorpos = lista.filter((p) => pecas[p.ref].status === 1).length;
  let r = titulo(
    'Lacunas do desenho',
    lista.length + ' terminais',
    emCorpos + ' em componentes com corpo visível',
  );
  r += `<p class="nota">Uma ilha sem destino no desenho pode ter ligação na placa física. O X do esquema registra essa incerteza.</p>`;
  r += acao('guia-fotos','Guia de fotos','images','inteira viva');
  for (const montado of [true, false]) {
    const parte = lista.filter((p) => (pecas[p.ref].status === 1) === montado);
    r += secao(
      (montado ? 'Peças montadas' : 'Montagem a conferir') + ' · ' + parte.length,
      parte.map((p) => itemPino(p, true)).join(''),
    );
  }
  return r;
}
function painelRef() {
  const p = pecas[u.ref],
    f = u.fio && fios[u.fio];
  const tituloRef = apodos[p.ref] || display(p);
  let html = titulo(
    p.stage.slice(2) + ' · ' + faceDe(p),
    p.ref + ' · ' + tituloRef,
    [apodos[p.ref] ? display(p) : '', estado(p.status)].filter(Boolean).join(' · '),
  );
  html += `<div class="horizontal">${acao('foco', 'Enquadrar', 'focus', 'viva')}${u.modo === 'mapa' ? acao('mostrar3d', 'Ver em 3D', 'box') : acao('mostrar-pinos', 'Ver trilhas', 'route')}</div>`;
  if (f)
    html += secao(
      f.id + ' · ' + f.solda,
      `<p>${f.nota}</p>${acao('solda', 'Localizar ' + f.solda + ' no verso', 'crosshair', 'inteira viva')}`,
    );
  if (p.ref === 'T1') html += caixaFios();
  else if (p.note) html += secao('Evidência', `<p>${esc(p.note)}</p>`);
  if (p.status !== 1 && p.status !== 3)
    html += `<div class="nota">O corpo desta peça não foi confirmado. Consulte a posição marcada no mapa de terminais.</div>`;
  const fotos = [...p.photos].sort((a, b) => Number(b.startsWith('M')) - Number(a.startsWith('M')));
  html += secao('Fotos da peça', minis(fotos), link('acervo', 'Acervo'));
  if (p.pads.length)
    html += secao(
      'Terminais · ' + p.pads.length,
      p.pads.map((pin) => itemPino(pinos[p.ref + '.' + pin.num])).join('') +
        legenda() +
        `<p class="obs">O símbolo indica a evidência local. Selecione um pino para seguir a rede proposta.</p>`,
    );
  if (p.ref === 'T1') html += secao('Identificação', `<p>${esc(p.note)}</p>`);
  html += secao(
    'Posição estimada',
    `<p>Centro na vista frontal, medido a partir do canto superior esquerdo.</p>
 <p class="mono">X ${num(p.x)} mm · Y ${num(p.y)} mm</p><p>Envelope aproximado de ${[p.w, p.h, p.z].map((x) => num(x)).join(' × ')} mm.</p>`,
  );
  if (p.ref === 'XG1') html += secao('Peça junto à resina', posicao('XQ1'));
  return html;
}
function painelRede() {
  const p = pinInfo(u.pino),
    lista = redes[u.rede] || [],
    fio = p && p.ref === 'T1' && fios[p.num];
  const campo = p
    ? [p.key, p.spot, fio ? fio.id : '', p.name === p.num || fio ? '' : p.name].filter(Boolean).join(' · ')
    : 'Rede proposta';
  let r = titulo(
    campo,
    u.rede || 'Em aberto',
    p
      ? D.cad.grades[p.grade] + ' · ' + (p.drill ? 'Passante' : faceDe(pecas[p.ref]))
      : 'Atribuições do modelo',
  );
  if (p)
    r += `<div class="horizontal">${acao('foco', 'Enquadrar', 'crosshair', 'viva')}${acao('origem', 'Ver ' + p.ref, 'cpu')}</div>`;
  if (p && pecas[p.ref].aba && p.name === 'D')
    r +=
      '<p class="nota">A linha tracejada delimita a área de dreno estimada sob o DFN. No KiCad, essa extensão da ilha 5 fica na mesma rede dos contatos 5 a 8.</p>';
  if (p) r += comparar(p);
  if (fio) r += `<div class="nota">${esc(fio.nota)}</div>`;
  if (!u.rede) {
    r +=
      `<div class="nota">A fotografia não estabelece a ligação de ${p.key}. O desenho deixa o destino em aberto.</div>` +
      secao('Ver evidências', minis(pecas[p.ref].photos)) +
      acao('guia-fotos','Guia de fotos','images','inteira viva') +
      acao('abertos', 'Todos os terminais em aberto', 'list-checks', 'inteira');
    return r;
  }
  if (u.rede.startsWith('U9_') || u.rede === 'R58_59') {
    r += `<p class="nota">Trecho local. O ponto final da ligação e sua função na placa são desconhecidos.</p>`;
  }
  const trechos = D.rota.tracks.filter((t) => t[1] === u.rede);
  r += dados([
    [lista.length, 'terminais'],
    [trechos.length, 'trechos'],
    [D.rota.vias.filter((v) => v[2] === u.rede).length, 'vias'],
  ]);
  r += secao('Nesta rede', lista.map((q) => itemPino(q, true)).join('') + legenda());
  r += secao('Percursos nesta rede', trilhasLegenda(trechos));
  return r;
}
function painelTransformador() {
  const a = camadas[u.camada];
  let html = titulo('Transformador · T1', 'ATQ27-455', 'Construção compatível com a ficha da Semitel', false);
  html += dados([
    ['31 : 4', 'espiras'],
    ['7,75', 'relação'],
    ['3', 'auxiliares'],
  ]);
  html += secao(
    'Camadas e enrolamentos',
    Object.entries(camadas)
      .map(
        ([k, b]) => `<button class="fila ${k === u.camada ? 'sel' : ''}" data-camada="${k}">
 <span class="fio" style="--cor:${b.cor}"></span><span class="pin">${b.sigla}</span><span class="central">${b.nome}</span><span class="chip">${b.curto}</span></button>`,
      )
      .join('') +
      `<p style="margin-top:12px">${a.texto}</p><p class="obs">A separação e a cor das camadas são ilustrativas. As medidas da ficha são do modelo de referência.</p>`,
  );
  html +=
    caixaFios() +
    secao('Conferir nas fotos', minis(['1', '4', '20', '22'])) +
    secao(
      'Referência',
      `<p>A ficha especifica 700 µH ±10% entre os pinos 3 e 5. As cinco amostras deram média de 706,40 µH. A indutância de dispersão média foi 3,34 µH.</p>
 <p><a rel="noreferrer" target="_blank" href="${urlT1}">Semitel · ATQ27-455, pp. 3, 4 e 7 ↗</a></p>`,
    );
  return html;
}
function painelCurvas() {
  const e = experiencias[u.exp];
  const eixo = e.eixo || (scope.freq
    ? 'Frequência de 10 Hz a 10 MHz em escala logarítmica.'
    : scope.arquivo.apos_abertura_us
      ? 'Tempo relativo à abertura de XQ1.'
      : 'Tempo a partir do início do recorte em ' + num(scope.arquivo.tempo_s[0] * 1000, 5) + ' ms.');
  let html = titulo('Bancada virtual · ngspice', e.nome, 'Simulação com parâmetros estimados', false);
  html += `<p style="margin-top:14px">${e.texto}</p>`;
  html += secao(
    'Leitura do cursor',
    scope.vals
      .map(
        ({ min, max, nome, un, dec }, i) => `<div class="valor" id="leitura${i}"></div>
 <p class="micro">${nome}</p><p class="obs" style="margin:5px 0 13px">De ${num(min, dec)} a ${num(max, dec)} ${un} nesta janela.</p>`,
      )
      .join('') +
      `<p class="obs">Mova o cursor sobre o gráfico ou use as setas para percorrer as amostras. ${e.comum ? 'As duas curvas têm a mesma escala vertical.' : 'A escala de cada curva se adapta ao ensaio.'}</p>`,
  );
  html += secao('Componentes relacionados', e.refs.map((k) => posicao(k)).join(''));
  html += secao(
    'Condições',
    `<p>${e.nota}</p><p class="obs">${eixo}</p>` +
      acao('baixar', 'Salvar amostras em CSV', 'download', 'inteira'),
  );
  return html;
}
function barras() {
  if (u.face === 'F' && u.traco === 'original') u.traco = u.anterior || 'tudo';
  const zoom =
    bot('menos', 'Afastar', 'minus') +
    bot('ajustar', 'Restaurar o enquadramento', 'scan') +
    bot('mais', 'Aproximar', 'plus');
  const rotulos = bot(
    'rotulos',
    'Exibir ou ocultar rótulos',
    'tags',
    u.rotulos,
    '<span class="textoico">Rótulos</span>',
  );
  let cima = '',
    baixo = '',
    canto = '';
  if (u.modo === 'placa') {
    cima = Object.entries({ iso: 'Perspectiva', F: 'Frente', B: 'Verso', exp: 'Explodida' })
      .map(([k, t]) => bot('vista-' + k, t, '', k === u.vista))
      .join('');
    baixo =
      zoom +
      divisor +
      rotulos +
      bot('cabos', 'Mostrar ou ocultar chicotes', 'cable', u.cabos, '<span class="textoico">Chicotes</span>');
    canto = '3D · Montagem';
  } else if (u.modo === 't1') {
    cima =
      bot('fechar-t1', 'Montado', '', u.abertura === 0) +
      `<label class="controle">${barra('abrir', 'Separação das camadas', Math.round(u.abertura * 100))}</label>` +
      bot('abrir-t1', 'Camadas', '', u.abertura > 0.17);
    baixo = zoom + divisor + rotulos;
    canto = 'T1 · Corte';
  } else if (u.modo === 'mapa') {
    cima =
      bot('face-F', 'Frente', '', u.face === 'F') +
      bot('face-B', 'Verso', '', u.face === 'B') +
      divisor +
      select(
        'percursos',
        'Filtrar percursos',
        {
          tudo: 'Todos os trechos',
          foto: 'Guiados pela foto',
          nada: 'Sem traçado',
          ...(u.face === 'B' ? { original: 'Só a foto' } : {}),
        },
        u.traco,
        'compacta',
      ) +
      (u.traco === 'tudo' ? bot('zonas', 'Exibir os contornos de zona', 'layers', u.zonas) : '');
    baixo = zoom + divisor + rotulos;
    if (u.face === 'B')
      baixo +=
        divisor +
        select(
          'tomada',
          'Foto alinhada com o verso',
          Object.fromEntries(Object.keys(D.alinhadas).map((n) => [n, fotoId(n)])),
          u.tomada,
        ) +
        (u.traco === 'original'
          ? bot('voltar-foto', 'Voltar ao traçado', 'layers')
          : `<label class="controle">${barra('foto07', 'Opacidade da foto alinhada', Math.round(u.foto * 100))}</label>`);
    canto = u.rede ? 'Rede · ' + u.rede : 'Cobre proposto';
  } else {
    const e = experiencias[u.exp];
    cima = select(
      'experiencia',
      'Escolher ensaio',
      Object.fromEntries(Object.entries(experiencias).map(([k, c]) => [k, c.nome])),
      u.exp,
    );
    if (Object.keys(e.arquivos).length > 1)
      cima += divisor + select('escolha', 'Condições do ensaio', e.arquivos, u.ensaio);
    baixo =
      bot('prev', 'Amostra anterior', 'arrow-left') +
      `<label class="controle">${barra('amostra', scope.freq ? 'Frequência de leitura' : 'Instante de leitura', scope.cursor, 0, scope.tempo.length - 1)}
   <output id="tempo" style="min-width:80px" aria-label="${scope.freq ? 'Frequência' : 'Tempo'}"></output></label>` +
      bot('next', 'Amostra seguinte', 'arrow-right');
    canto = 'Simulação';
  }
  if (montagem.semWebGL && ['placa', 't1'].includes(u.modo)) {
    cima = u.modo === 't1' ? '' : cima;
    baixo = bot(
      'ver-mapa',
      'Imagem fixa · abra o mapa interativo',
      'route',
      false,
      'Imagem fixa · ver trilhas',
    );
    canto = 'Sem WebGL';
  }
  $('estados').innerHTML = cima;
  $('navbaixo').innerHTML = baixo;
  $('ambiente').textContent = canto;
  $('escala').innerHTML = '';
}
function painel() {
  const t = $('detalhes');
  if (u.marca)
    t.innerHTML =
      titulo('Referência óptica', 'S34 · Borda', 'Verso · marca circular') +
      '<p class="nota">Atribuição elétrica desconhecida. Esta observação fica fora da lista dos 313 terminais.</p>' +
      secao('Conferir nas fotos', minis(['7', '16', '23'])) +
      acao('foco', 'Enquadrar', 'focus', 'inteira');
  else if (u.modo === 'curvas') t.innerHTML = painelCurvas();
  else if (u.modo === 't1') t.innerHTML = painelTransformador();
  else if (u.abertos) t.innerHTML = painelAbertos();
  else if (u.rede || u.pino) t.innerHTML = painelRede();
  else if (u.ref) t.innerHTML = painelRef();
  else t.innerHTML = inicioPainel();
  t.scrollTop = 0;
}
function tela(redefinir = true, animar = true) {
  fecharLista();
  tooltip('');
  const em3d = ['placa', 't1'].includes(u.modo);
  $('modelo').hidden = !em3d || montagem.semWebGL;
  $('etiquetas').hidden = !em3d || montagem.semWebGL;
  $('reserva').hidden = true;
  $('mapa').hidden = u.modo !== 'mapa';
  $('curva').hidden = u.modo !== 'curvas';
  $('modos').innerHTML = Object.entries(modos)
    .map(([k, [txt, ico]]) => bot('ver-' + k, txt, ico, k === u.modo, txt))
    .join('');
  if (em3d) {
    montagem.dimensionar();
    if (redefinir || montagem.semWebGL) montagem.padrao(u.vista, animar);
  } else if (u.modo === 'mapa') {
    mapa.dimensionar();
    if (redefinir) mapa.padrao();
  } else scope.configurar();
  barras();
  painel();
  if (em3d) montagem.pedir();
  if (u.modo === 'curvas') scope.pedir();
  if (u.modo === 'mapa') mapa.pedir();
}
function limpar() {
  Object.assign(u, { ref: '', rede: '', pino: '', fio: '', marca: false, abertos: false });
}
function abrirModo(k) {
  if (!modos[k]) return;
  const antes = u.modo;
  u.modo = k;
  if (k === 't1' || k === 'curvas' || antes === 'curvas' || antes === 't1') limpar();
  else {
    u.rede = '';
    u.pino = '';
    u.abertos = false;
    u.marca = false;
  }
  if (k === 'placa') {
    if (u.ref && pecas[u.ref].face === 'B') u.vista = 'B';
    else u.vista = 'iso';
  }
  if (k === 'mapa') {
    if (u.ref) u.face = pecas[u.ref].pads.some((p) => p.drill) ? 'B' : pecas[u.ref].face;
    if (!u.ref) u.face = 'B';
  }
  tela(true, antes === k);
}
function selecionarRef(ref, centralizar = true) {
  if (!pecas[ref]) return;
  const p = pecas[ref],
    map = u.modo === 'mapa';
  limpar();
  u.ref = ref;
  if (p.status === 0 || p.status === 2 || map) {
    u.modo = 'mapa';
    u.face = p.pads.some((p) => p.drill) && map ? u.face : p.face;
    if (u.traco === 'original') u.traco = u.anterior || 'tudo';
    if (u.face === 'B' && !contemFoto(u.tomada, p.x, p.y)) u.tomada = '7';
    tela(centralizar, false);
    if (centralizar) mapa.focar(ref);
  } else {
    const antes = u.modo;
    u.modo = 'placa';
    if (centralizar) u.vista = 'zoom';
    else if (antes !== 'placa') u.vista = p.face === 'F' ? 'iso' : 'B';
    tela(centralizar || antes !== 'placa', antes === 'placa');
  }
}
function selecionarFio(id, centralizar = true) {
  if (!fios[id]) return;
  const antes = u.modo;
  limpar();
  u.modo = 'placa';
  u.ref = 'T1';
  u.fio = id;
  if (centralizar) u.vista = 'fio';
  tela(centralizar, antes === 'placa');
}
function selecionarCamada(id) {
  if (!camadas[id]) return;
  u.camada = id;
  if (u.abertura < 0.38 && id !== 'faixa') {
    u.abertura = 0.89;
    tela();
    return;
  }
  painel();
  montagem.pedir();
}
function selecionarPino(key, preservar = false) {
  const p = pinInfo(key);
  if (!p) return;
  const manter = u.modo === 'mapa' && preservar;
  const era = u.face;
  limpar();
  u.ref = p.ref;
  u.pino = key;
  u.rede = p.net;
  u.face = p.drill ? (manter ? era : 'B') : pecas[p.ref].face;
  if ((u.traco === 'nada' && !preservar) || u.traco === 'original') u.traco = 'tudo';
  if (u.face === 'B' && !contemFoto(u.tomada, p.x, p.y)) u.tomada = '7';
  u.modo = 'mapa';
  tela(!manter, false);
  if (!manter && !p.net) mapa.focar(p.ref);
}
function selecionarRede(k) {
  if (!redes[k]) return;
  const preservar = u.modo === 'mapa';
  limpar();
  u.modo = 'mapa';
  u.rede = k;
  u.traco = 'tudo';
  const pb = D.rota.tracks.filter((t) => t[1] === k && t[0] === 'B').length;
  const pf = D.rota.tracks.filter((t) => t[1] === k && t[0] === 'F').length;
  if (!preservar || (u.face === 'B' && !pb) || (u.face === 'F' && !pf)) u.face = pb >= pf ? 'B' : 'F';
  tela(!preservar, false);
}
function focar() {
  if (u.marca) {
    mapa.x = +borda.x;
    mapa.y = mapa.sy(+borda.y);
    mapa.zoom = 4;
    mapa.pedir();
    return;
  }
  if (!u.ref) return;
  if (u.modo === 'placa') {
    u.vista = u.fio ? 'fio' : 'zoom';
    barras();
    montagem.padrao();
  } else mapa.focar(u.ref);
}
function abrirAbertos() {
  limpar();
  u.modo = 'mapa';
  u.abertos = true;
  u.face = 'B';
  u.traco = 'tudo';
  tela();
}
function fecharLista() {
  $('catalogo').hidden = true;
  $('detalhes').hidden = false;
  $('filtro').value = '';
  $('filtro').blur();
  $('lista').classList.remove('on');
  u.filtro = 'todas';
}
function catalogo() {
  $('lista').classList.add('on');
  $('catalogo').hidden = false;
  $('detalhes').hidden = true;
  const termo = pesquisar($('filtro').value);
  const especiais = { ...Object.fromEntries(Object.entries(fios).map(([k, f]) => [f.id, 'T1.' + k])) };
  const res = Object.values(pinos).filter(
    (p) => termo && [p.key, p.spot, especiais[termo] === p.key ? termo : ''].includes(termo),
  );
  const arr = nomes
    .filter((k) => {
      const p = pecas[k];
      if (u.filtro === 'abertos' && !pendentes.includes(k)) return false;
      if (['F', 'B'].includes(u.filtro) && p.face !== u.filtro) return false;
      return (
        !termo ||
        pesquisar(
          [
            k,
            display(p),
            p.val,
            p.stage.slice(2),
            apodos[k],
            p.ref === 'T1' ? 'T1_YELLOW T1_WHITE T1_BLACK branco preto dourado amarelo' : '',
            ...p.pads.flatMap((z) => [z.spot, z.net, k + '.' + z.num]),
          ].join(' '),
        ).includes(termo)
      );
    })
    .sort((a, b) => (a === termo ? -1 : b === termo ? 1 : 0));
  const nets =
    termo && u.filtro === 'todas'
      ? Object.keys(redes)
          .filter((n) => n.includes(termo))
          .sort((a, b) => (a === termo ? -1 : b === termo ? 1 : 0))
      : [];
  let filtros = { todas: 'Todas', F: 'Frente', B: 'Verso', abertos: 'Em aberto' };
  $('catalogo').innerHTML =
    `<div class="cab"><h3>Índice de posições</h3>${bot('fechar-lista', 'Fechar lista', 'x')}</div><div class="filtros">${Object.entries(
      filtros,
    )
      .map(([k, t]) => bot('filtro-' + k, t, '', u.filtro === k))
      .join('')}</div>` +
    (termo === 'S34' ? acao('s34', 'S34 · marca na borda', 'circle-dashed', 'inteira') : '') +
    (res.length ? res.map((p) => itemPino(p, true)).join('') : '') +
    (nets.length ? `<div class="micro">Redes · ${nets.length}</div>` + nets.map(linhaRede).join('') : '') +
    (arr.length
      ? `<div class="micro" style="margin:9px 0">Posições · ${arr.length}</div>` +
        arr.map((k) => posicao(k, pendentes.includes(k) ? 'Há terminais em aberto' : '')).join('')
      : !nets.length && termo !== 'S34'
        ? '<p class="vazio">Nenhuma posição encontrada neste filtro.</p>'
        : '');
  $('catalogo').scrollTop = 0;
}
const urlT1 = 'https://www.semitelint.com/download_detail_74e1jUltPYLMrhzK6ECpi3re4poKWQueoWqFWS6Z4BA#page=3';
const urlBase = 'https://github.com/tarikdsm/Placa_potencia_DM';
function modal(nome, conteudo) {
  $('mtitulo').textContent = nome;
  $('conteudo').innerHTML = conteudo;
  if (!$('modal').open) $('modal').showModal();
  $('conteudo').scrollTop = 0;
}
function galeria() {
  acervoAtivo = Object.keys(D.fotos);
  modal(
    `Acervo · 23 fotos e ${Object.keys(D.micro).length} micrografias`,
    '<div class="galeria">' + acervoAtivo.map((id) => imagem(id, true)).join('') + '</div>',
  );
}
function mostrarFoto(id) {
  if (!D.fotos[id]) return;
  if (!$('modal').open) acervoAtivo = u.ref ? pecas[u.ref].photos.slice() : Object.keys(D.fotos);
  if (!acervoAtivo.includes(id)) acervoAtivo = Object.keys(D.fotos);
  fotoAtual = acervoAtivo.indexOf(id);
  modal(
    fotoId(id) + (D.micro[id] ? ' · ' + D.micro[id] : ''),
    `<div class="foto" id="inspecionar-foto"><img id="foto-unica" draggable="false" alt="${fotoId(id)}" src="${D.fotos[id]}"></div><div class="navfoto">
 ${acao('anterior-foto', '<span>Anterior</span>', 'arrow-left')}${acao('diminuir-foto', '', 'zoom-out')}
 ${acao('ajustar-foto', '<span>Inteira</span>', 'scan')}${acao('ampliar-foto', '', 'zoom-in')}
 ${acao('proxima-foto', '<span>Próxima</span>', 'arrow-right')}${acao('acervo', '<span>Acervo</span>', 'images')}</div>`,
  );
  const obj = $('foto-unica');
  const valor = { M02: 1.45, M03: 1.9, M05: 1.65, M06: 3, M13: 1.9, M14: 1.7 }[id];
  if (valor) {
    const barra = $('conteudo').querySelector('.navfoto');
    barra.insertAdjacentHTML('beforeend', acao('luz-foto', '<span>Realce</span>', 'eye'));
    const btn = barra.querySelector('[data-acao="luz-foto"]');
    btn.title = 'Alternar realce de luminosidade';
    btn.setAttribute('aria-label', btn.title);
    const iluminar = (ligado) => {
      btn.setAttribute('aria-pressed', ligado);
      obj.style.filter = ligado ? `brightness(${valor}) contrast(1.08)` : 'none';
      btn.style.color = ligado ? '#5aefdb' : '';
    };
    btn.onclick = () => iluminar(btn.getAttribute('aria-pressed') !== 'true');
    iluminar(true);
  }
  let z = 1,
    x = 0,
    y = 0;
  const atualiza = () => {
    obj.style.transform = `translate(${x}px,${y}px) scale(${z})`;
  };
  const zoom = (f, a, b) => {
    const pai = $('inspecionar-foto'),
      sz = lim(z * f, 1, 12);
    a = (a ?? pai.clientWidth * 0.5) - pai.clientWidth * 0.5;
    b = (b ?? pai.clientHeight * 0.5) - pai.clientHeight * 0.5;
    x = a + ((x - a) * sz) / z;
    y = b + ((y - b) * sz) / z;
    z = sz;
    if (z === 1) x = y = 0;
    atualiza();
  };
  gestos($('inspecionar-foto'), {
    mover: (dx, dy) => {
      x += dx;
      y += dy;
      atualiza();
    },
    zoom,
    selecionar: (a, b) => zoom(z === 1 ? 2.3 : 0.01, a, b),
  });
  const ctl = $('conteudo');
  for (const [a, k] of [
    ['diminuir-foto', 0.72],
    ['ampliar-foto', 1.33],
    ['ajustar-foto', 0.001],
  ]) {
    const btn = ctl.querySelector('[data-acao="' + a + '"]');
    btn.setAttribute('aria-label', a.replaceAll('-', ' '));
    btn.title = a.replaceAll('-', ' ');
    btn.onclick = () => zoom(k);
  }
}
function fotoPasso(k) {
  mostrarFoto(acervoAtivo[(fotoAtual + k + acervoAtivo.length) % acervoAtivo.length]);
}
function ajuda() {
  modal(
    'Guia de inspeção e fontes',
    `<div class="ajuda">
 <h2>Como ler esta reconstrução</h2>
 <p>Este é um estudo independente da fonte 11-03259-07 do UniFi Dream Router. A montagem, o mapa de cobre, as imagens de consulta e as curvas funcionam neste arquivo sem conexão. Os links de referência abaixo usam a internet.</p>
 <p class="nota"><b>Não fabricar ou energizar.</b> A placa real se conecta à rede. Os capacitores podem manter energia perigosa. O modelo não tem validação elétrica, térmica, mecânica ou de isolamento.</p>
 <h2>Explorar a placa</h2>
 <p><b>Placa 3D.</b> Arraste para girar. A roda ou o gesto de pinça muda o zoom. Arraste com Shift ou use dois dedos para deslocar. Selecione uma peça para abrir a ficha, as imagens e a lista de pinos. Sem WebGL, as vistas de referência substituem o modelo móvel.</p>
 <p><b>Trilhas.</b> O verso gira em torno do eixo horizontal. O seletor de fotos permite comparar 13 vistas alinhadas com o desenho. A linha pontilhada delimita o enquadramento disponível. Mova a barra para ajustar a transparência. Use F ou “Só a foto” para esconder as marcações. Ao escolher uma ilha, o painel oferece as tomadas que contêm sua posição. Selecione um pino ou um trecho para seguir uma rede. O seletor de percursos filtra os segmentos. O ícone de camadas mostra os contornos propostos das zonas antes do preenchimento pelo KiCad.</p>
 <p><b>Busca.</b> Use uma referência como U4, um pino como PU1.3, uma solda como S24 ou uma rede como RET_SW. O prefixo X indica uma referência local. A tecla / abre a busca. Esc fecha a galeria ou o índice.</p>
 <p><b>T1.</b> As quatro seções da bobina e a folha de cobre podem ser afastadas para leitura. A ordem de separação vertical é ilustrativa. Os botões de cor levam aos três fios confirmados pelo proprietário.</p>
 <p><b>Simulação.</b> Os gráficos apresentam amostras dos CSV exportados do ngspice. A seta esquerda e a direita movem o cursor entre amostras. Os comandos do modelo inicial são normalizados. Na seção PU1 há tensões de porta calculadas em volts. A comparação de picos usa interpolação entre as amostras dos dois circuitos.</p>
 <h2>Evidência local e roteiro proposto</h2>${legenda()}
 <p style="margin-top:12px">${porGrau('+')} terminais com cobre local aparente, ${porGrau('~')} inferências, ${porGrau('?')} hipóteses e ${semRede} em aberto. Uma classificação local não comprova toda a rede. As 119 posições incluem 106 componentes, cinco locais livres, sete a rever e a área de resina. Os ${D.rota.tracks.length} segmentos, ${D.rota.vias.length} vias e ${D.rota.planes.length} zonas descrevem uma alternativa de roteamento em duas faces.</p>
 <h2>Referências e arquivos</h2>
 <p><a target="_blank" rel="noreferrer" href="${urlT1}">Semitel · ATQ27-455</a> · <a target="_blank" rel="noreferrer" href="https://www.ti.com/lit/ds/symlink/lm5121.pdf">TI · LM5121</a> · <a target="_blank" rel="noreferrer" href="https://techspecs.ui.com/unifi/cloud-gateways/udr">Ubiquiti · UDR</a> · <a target="_blank" rel="noreferrer" href="https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333">Energia armazenada</a>.</p>
 <p><a target="_blank" rel="noreferrer" href="${urlBase}/tree/main/revisao09">Modelo, hipóteses, biblioteca de dados e KiCad</a> · <a target="_blank" rel="noreferrer" href="${urlBase}/releases/tag/placa-09">Filme e downloads</a>.</p>
 <p>Imagens do acervo do projeto. Geometria gerada a partir dos dados da R09. Interface com Three.js, Lucide, Manrope e IBM Plex Mono. As licenças acompanham o código-fonte deste HTML.</p></div>`,
  );
}
function baixar() {
  const v = scope.arquivo,
    cols = Object.keys(v);
  const linhas = [cols.join(';'), ...v[cols[0]].map((_, idx) => cols.map((k) => v[k][idx]).join(';'))];
  const url = URL.createObjectURL(new Blob([linhas.join('\n') + '\n'], { type: 'text/csv;charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = u.ensaio + '-amostras.csv';
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 500);
}
function acionar(id) {
  if (!id) return;
  if (id.startsWith('ver-')) {
    abrirModo(id.slice(4));
    return;
  }
  if (id.startsWith('vista-')) {
    u.vista = id.slice(6);
    barras();
    montagem.padrao();
    return;
  }
  if (id.startsWith('filtro-')) {
    u.filtro = id.slice(7);
    catalogo();
    return;
  }
  if (id.startsWith('face-')) {
    const f = id.slice(5);
    if (u.face !== f) {
      u.face = f;
      if (f === 'F' && u.traco === 'original') u.traco = u.anterior || 'tudo';
      mapa.y = 75 - mapa.y;
    }
    barras();
    mapa.pedir();
    if (u.marca && u.face === 'F') u.marca = false;
    if (!u.abertos) painel();
    return;
  }
  const zona = u.modo === 'mapa' ? mapa : montagem;
  switch (id) {
    case 'mais':
      zona.mudarZoom(1.32);
      break;
    case 'menos':
      zona.mudarZoom(1 / 1.32);
      break;
    case 'ajustar':
      if (u.modo === 'placa' && ['zoom', 'fio'].includes(u.vista)) {
        u.vista = pecas[u.ref]?.face === 'B' ? 'B' : 'iso';
        barras();
      }
      zona.padrao();
      break;
    case 'voltar-foto':
      alternarFoto();
      break;
    case 'rotulos':
      u.rotulos = !u.rotulos;
      barras();
      zona.pedir();
      break;
    case 'cabos':
      u.cabos = !u.cabos;
      barras();
      montagem.pedir();
      break;
    case 'zonas':
      u.zonas = !u.zonas;
      barras();
      mapa.pedir();
      break;
    case 'limpar':
      limpar();
      if (u.modo === 'placa') u.vista = 'iso';
      tela();
      break;
    case 'guia-fotos':
      guiaFotos(Math.max(0,alvos.findIndex(a=>a.pontos.some(p=>p[0]===u.pino))));
      break;
    case 'abertos':
      abrirAbertos();
      break;
    case 'todas':
      $('filtro').focus();
      catalogo();
      break;
    case 'fechar-lista':
      fecharLista();
      break;
    case 'foco':
      focar();
      break;
    case 'mostrar3d':
      u.modo = 'placa';
      selecionarRef(u.ref);
      break;
    case 'mostrar-pinos':
      if (u.ref === 'XG1') {
        selecionarRef('XQ1', false);
        u.ref = 'XQ1';
      }
      u.modo = 'mapa';
      u.face = pecas[u.ref].pads.some((p) => p.drill) ? 'B' : pecas[u.ref].face;
      tela();
      mapa.focar(u.ref);
      break;
    case 'origem':
      u.modo = 'placa';
      selecionarRef(u.ref);
      break;
    case 's34':
      limpar();
      u.modo = 'mapa';
      u.face = 'B';
      u.foto = 0.67;
      u.tomada = '7';
      u.traco = 'tudo';
      u.marca = true;
      tela();
      break;
    case 'solda':
      selecionarPino('T1.' + u.fio);
      break;
    case 'abrir-t1':
      u.abertura = 0.92;
      tela();
      break;
    case 'fechar-t1':
      u.abertura = 0;
      u.camada = 'faixa';
      tela();
      break;
    case 'acervo':
      galeria();
      break;
    case 'anterior-foto':
      fotoPasso(-1);
      break;
    case 'proxima-foto':
      fotoPasso(1);
      break;
    case 'prev':
      scope.mover(-1);
      break;
    case 'next':
      scope.mover(1);
      break;
    case 'baixar':
      baixar();
      break;
  }
}
function dimensao() {
  if (u.modo === 'mapa') mapa.dimensionar();
  else if (u.modo === 'curvas') scope.dimensionar();
  else montagem.dimensionar();
}
function iniciar() {
  document
    .querySelectorAll('[data-icon]')
    .forEach((el) => el.insertAdjacentHTML('afterbegin', ic(el.dataset.icon)));
  montagem = new Montagem($('modelo'));
  mapa = new Tracado($('mapa'));
  scope = new Oscilo($('curva'));
  $('carregando').hidden = true;
  document.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) {
      if (!e.target.closest('aside,dialog') && !$('catalogo').hidden) fecharLista();
      return;
    }
    const a = b.dataset;
    if (a.guia !== undefined) guiaFotos(Number(a.guia));
    else if (a.localizar) {
      $('modal').close();
      selecionarPino(a.localizar);
      if (u.face === 'B') trocarFoto('8', true);
    }
    else if (a.ref) selecionarRef(a.ref, !b.closest('#etiquetas'));
    else if (a.pino) selecionarPino(a.pino);
    else if (a.fio) selecionarFio(a.fio);
    else if (a.camada) selecionarCamada(a.camada);
    else if (a.rede) selecionarRede(a.rede);
    else if (a.alinhar) trocarFoto(a.alinhar, true);
    else if (a.foto) mostrarFoto(a.foto);
    else acionar(a.acao);
  });
  $('inicio').onclick = () => {
    u = estadoInicial();
    tela(true, false);
  };
  $('acervo').onclick = galeria;
  $('sobre').onclick = ajuda;
  $('fechar').onclick = () => $('modal').close();
  $('modal').onclick = (e) => {
    if (e.target === $('modal')) $('modal').close();
  };
  if (!document.fullscreenEnabled) $('cheia').hidden = true;
  $('cheia').onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  };
  document.addEventListener('fullscreenchange', () => {
    $('cheia').innerHTML = ic(document.fullscreenElement ? 'minimize' : 'maximize');
  });
  $('lista').onclick = () => {
    if ($('catalogo').hidden) {
      $('filtro').focus();
      catalogo();
    } else fecharLista();
  };
  $('filtro').addEventListener('focus', catalogo);
  $('filtro').addEventListener('input', catalogo);
  document.addEventListener('input', (e) => {
    const el = e.target;
    if (el.id === 'abrir') {
      u.abertura = +el.value / 100;
      montagem.padrao('iso', false);
      $('estados').querySelector('[data-acao="fechar-t1"]').classList.toggle('on', !u.abertura);
      $('estados')
        .querySelector('[data-acao="abrir-t1"]')
        .classList.toggle('on', u.abertura > 0.17);
    }
    if (el.id === 'foto07') {
      u.foto = +el.value / 100;
      mapa.pedir();
    }
    if (el.id === 'amostra') {
      scope.cursor = +el.value;
      scope.pedir();
    }
  });
  document.addEventListener('change', (e) => {
    const el = e.target;
    if (el.id === 'tomada') {
      trocarFoto(el.value);
      el.blur();
    }
    if (el.id === 'percursos') {
      if (el.value === 'original') u.anterior = u.traco;
      u.traco = el.value;
      barras();
      mapa.pedir();
    }
    if (el.id === 'experiencia') {
      u.exp = el.value;
      u.ensaio = Object.keys(experiencias[u.exp].arquivos)[0];
      tela();
    }
    if (el.id === 'escolha') {
      u.ensaio = el.value;
      tela();
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if ($('modal').open) {
      if ($('foto-unica') && e.key === 'ArrowLeft') fotoPasso(-1);
      if ($('foto-unica') && e.key === 'ArrowRight') fotoPasso(1);
      return;
    }
    if (e.key === 'Escape' && !$('catalogo').hidden) {
      e.preventDefault();
      fecharLista();
      return;
    }
    if (e.target === $('filtro')) {
      if (e.key === 'Enter')
        $('catalogo').querySelector('[data-pino],[data-rede],[data-ref],[data-acao="s34"]')?.click();
      return;
    }
    if (e.key.toLowerCase() === 'f' && !e.repeat && !e.target.matches('select')) alternarFoto();
    if (e.target.matches('select,input')) return;
    if (e.key === '/') {
      e.preventDefault();
      $('filtro').focus();
      return;
    }
    if (u.modo === 'curvas' && ['ArrowLeft', 'ArrowRight'].includes(e.key)) {
      e.preventDefault();
      scope.mover((e.key === 'ArrowLeft' ? -1 : 1) * (e.shiftKey ? 10 : 1));
    }
    if (u.modo !== 'curvas' && ['+', '=', '-'].includes(e.key)) acionar(e.key === '-' ? 'menos' : 'mais');
  });
  const observador = new ResizeObserver(dimensao);
  observador.observe($('visor'));
  document.fonts.ready.then(dimensao);
  tela(true, false);
  const alvo = location.hash.slice(1).toUpperCase();
  if (nomes.includes(alvo)) selecionarRef(alvo);
  else if (pinInfo(alvo)) selecionarPino(alvo);
  else if (redes[alvo]) selecionarRede(alvo);
  else if (alvo === 'GUIA') {
    abrirAbertos();
    guiaFotos();
  }
  else if (alvo === 'ABERTOS') abrirAbertos();
  else if (alvo === 'CAMADAS') abrirModo('t1');
  else if (alvo === 'CURVAS' || alvo.startsWith('CURVAS/')) {
    const nome = alvo.slice(7);
    for (const [tipo, e] of Object.entries(experiencias)) {
      const caso = Object.keys(e.arquivos).find((k) => k.toUpperCase() === nome);
      if (caso) {
        u.exp = tipo;
        u.ensaio = caso;
        break;
      }
    }
    abrirModo('curvas');
  }
}
iniciar();
