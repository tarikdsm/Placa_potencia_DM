/* Os anéis acompanham o CAD ou o ponto visível da solda. Os ajustes visuais são em mm na foto 08 retificada e em pixels na foto 05. Não movem o CAD. */
const alvos = [
  {
    nome: 'U4',
    face: 'Verso',
    foto: '8',
    titulo: 'Perto da gota azul',
    texto:
      'A junção entre R58 e R59 aparece à esquerda. A faixa entra sob U4 e some de vista. Os pontos 3 a 5 indicam três pinos de U4. O ponto 6 marca a extremidade de R34.',
    incluir:
      'Enquadre R58, R59 e as duas fileiras de U4. Inclua a via junto a R34 e o início das pistas no lado de C21.',
    limite: 'O corpo de U4 pode ocultar o destino mesmo com uma imagem nítida.',
    caixa: [0.45, 66, 18, 13.5],
    pontos: [
      ['R59.2', -89, -26],
      ['R58.1', -89, 32],
      ['U4.10', -31, -84],
      ['U4.9', 26, -84],
      ['U4.4', 25, 56, 9.4, 55.68],
      ['R34.2', 96, -10],
    ],
  },
  {
    nome: 'PR11',
    face: 'Frente',
    foto: '5',
    titulo: 'Entre PC58 e PC23',
    texto:
      'O pequeno corpo escuro fica na folga entre o capacitor cilíndrico de 47 µF e a cerâmica junto à borda. O adesivo do indutor encobre parte da região.',
    incluir:
      'Mostre as duas pontas e a superfície escura de PR11. Deixe PC23 e o sinal de positivo de PC58 na imagem para indicar a orientação.',
    limite: 'Os anéis desta foto indicam os extremos aparentes. A trilha sob a cola não é visível.',
    caixa: [108, 861, 752, 564],
    pontos: [
      ['PR11.1', -92, -109, 504, 1081],
      ['PR11.2', 65, -117, 566, 1079],
    ],
  },
  {
    nome: 'U9',
    face: 'Verso',
    foto: '8',
    titulo: 'Ao redor de U9',
    texto:
      'U9 está sem corpo. Há cinco terminais sem destino junto às duas fileiras de ilhas. O reflexo da solda dificulta distinguir uma ilha livre de uma peça escura.',
    incluir:
      'Inclua as duas fileiras, R61, R66 e as vias vizinhas. Uma vista perpendicular e outra com luz lateral ajudam a distinguir relevo e cobre.',
    limite: 'XSM5, XSM6 e XSM7 são identificadores locais. A função de U9 continua aberta.',
    caixa: [9.35, 36, 16, 12],
    pontos: [
      ['XSM5.1', -74, -31, 12.22, 29.3],
      ['R66.1', -74, 40, 12.22, 28.08],
      ['R61.2', 40, -83, 23.46, 31.92],
      ['XSM6.2', 52, -9, 23.46, 30.64],
      ['XSM7.2', 50, 77, 23.46, 29.35],
    ],
  },
];

function guiaFotos(indice = 0) {
  const alvo = alvos[indice];
  if (!alvo) return;
  const frente = alvo.face === 'Frente';
  const [x, y, w, h] = alvo.caixa;
  const escolha = alvos
    .map(
      (alvo, i) =>
        `<button data-guia="${i}" aria-pressed="${indice === i}">${alvo.nome} <span>${alvo.pontos.length}</span></button>`,
    )
    .join('');
  let rotulos = '',
    marcas = '';
  alvo.pontos.forEach(([nome, dx, dy, px, py], i) => {
    const p = pinInfo(nome);
    const sx = (800 * ((px ?? p.x) - x)) / w;
    const sy = (600 * (frente ? py - y : y - (py ?? p.y))) / h;
    const n = i + 1;
    const d = Math.hypot(dx, dy);
    marcas += `<g transform="translate(${sx} ${sy})">
      <path d="M${(dx * 18) / d},${(dy * 18) / d} L${dx},${dy}" stroke="#0e2230" stroke-width="8"/>
      <path d="M${(dx * 18) / d},${(dy * 18) / d} L${dx},${dy}" stroke="#ffe080" stroke-width="4"/>
      <circle r="17" fill="none" stroke="#122631" stroke-width="8"/>
      <circle r="17" fill="none" stroke="#ffe080" stroke-width="4"/>
      <circle cx="${dx}" cy="${dy}" r="24" fill="#ffe080" stroke="#0b2030" stroke-width="3"/>
      <text x="${dx}" y="${dy + 9}" text-anchor="middle" font-size="27" font-weight="800" fill="#0c202d">${n}</text>
    </g>`;
    rotulos += `<button data-localizar="${nome}" title="Localizar ${nome} nas trilhas"><b>${n}</b>${nome}</button>`;
  });
  modal(
    'Guia de fotos · terminais em aberto',
    `<article class="guia">
     <nav aria-label="Escolher região">${escolha}</nav>
     <div class="guiaMiolo">
       <div>
         <div class="guiaFoto">
           <canvas width="800" height="600" aria-label="${fotoId(alvo.foto)} · ${alvo.nome}"></canvas>
           <svg aria-hidden="true" viewBox="0 0 800 600">${marcas}</svg>
         </div>
         <div class="guiaBarra"><span>${fotoId(alvo.foto)} · ${alvo.face}</span>
         <button id="guiaSinais" aria-pressed="true">Ocultar pontos</button></div>
       </div>
       <div>
         <p class="guiaTopo">Região 0${indice + 1} &nbsp; / &nbsp; ${alvo.pontos.length} terminais</p>
         <h2>${alvo.titulo}</h2>
         <p>${alvo.texto}</p>
         <div class="guiaPins">${rotulos}</div>
         <p class="guiaTopo">O que incluir na foto</p>
         <p>${alvo.incluir}</p>
         <small>${alvo.limite}</small>
       </div>
     </div>
     <footer>Os pontos são aproximados. Selecione uma referência numerada para abrir o mapa. Use apenas imagens obtidas em condições seguras, sem energizar, tocar ou desmontar a fonte.</footer></article>`,
  );
  const tela = document.querySelector('.guiaFoto canvas');
  const foto = new Image();
  const reg = frente ? null : D.alinhadas[alvo.foto];
  foto.onload = () => {
    const [a, b, c, d] = frente ? [0, 0, 2880, 3840] : reg.caixa;
    const kx = foto.naturalWidth / c,
      ky = foto.naturalHeight / d;
    const sy = frente ? y : b - y;
    tela.getContext('2d').drawImage(foto, (x - a) * kx, sy * ky, w * kx, h * ky, 0, 0, 800, 600);
    tela.dataset.pronta = '1';
  };
  foto.src = frente ? D.fotos[alvo.foto] : reg.imagem;
  const btn = $('guiaSinais');
  btn.onclick = () => {
    const ver = btn.getAttribute('aria-pressed') !== 'true';
    document.querySelector('.guiaFoto svg').style.visibility = ver ? 'visible' : 'hidden';
    btn.setAttribute('aria-pressed', String(ver));
    btn.textContent = ver ? 'Ocultar pontos' : 'Mostrar pontos';
  };
}
