"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const dados = JSON.parse($("dados").textContent);
  $("dados").remove();
  const { fotos, pecas, pinos, isoladas, marcas, rotas, nova, micro, centros, faixas, eixos, estatistica } =
    dados;
  const vista = $("vista"),
    grafico = $("grafico"),
    g = grafico.getContext("2d");
  const cor = {
    foto: "#7affdf",
    G_PRI: "#ffc360",
    CS_PRI: "#5ee9ff",
    outra: "#ff94d4",
    escuro: "#08272f",
    claro: "#f6ffff",
  };
  const fios = { "T1.A": "T1_WHITE", "T1.B": "T1_BLACK", "T1.C": "T1_YELLOW" };
  const descFios = {
    "T1.A": "Branco, na parte de cima. O proprietário confirmou a solda S33.",
    "T1.B": "Preto, na parte de cima. O proprietário confirmou a solda S32.",
    "T1.C": "Dourado ou amarelo, embaixo. O proprietário confirmou a solda S24.",
  };
  const vizinhos = {
    A: ["R58.1", "T1", "XQ1"],
    B: ["R59.2", "U4"],
    C: ["U4.9", "U4.10", "XC6"],
    D: ["R34.1", "C38"],
    E: ["C38", "XC6.1"],
    F: ["R34.2", "U4.6"],
    G: ["XSM2.1", "XSM1.2", "H", "XQ1"],
    H: ["R21.1", "R20.1", "G", "XQ1.3"],
    I: ["R4.2", "U4.6", "C"],
  };
  const dadosAlt = {
    tracks: rotas.tracks.filter((t) => !["G_PRI", "CS_PRI"].includes(t[1])).concat(nova.tracks),
    vias: rotas.vias.filter((v) => !["G_PRI", "CS_PRI"].includes(v[2])).concat(nova.vias),
  };
  const minmax = (x, a, b) => Math.max(a, Math.min(b, x));
  const fmt = (x, n = 2) => x.toLocaleString("pt-BR", { minimumFractionDigits: n, maximumFractionDigits: n });
  const dois = (n) => String(n).padStart(2, "0");
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const e = {
    w: 0,
    h: 0,
    x: 0,
    y: 0,
    esc: 1,
    F: 12,
    B: 8,
    corte: 0.5,
    modo: "corte",
    camada: "foto",
    atual: "G",
    foco: "inicio",
    oculto: false,
    regua: false,
    med: [],
    hits: [],
    rede: "",
  };
  const tela = ([x, y]) => [(x - e.x) * e.esc + e.w / 2, (y - e.y) * e.esc + e.h / 2];
  const mm = ([x, y]) => [(x - e.w / 2) / e.esc + e.x, (y - e.h / 2) / e.esc + e.y];
  const coord = ([x, y]) => "X " + fmt(x) + "  Y " + fmt(y) + " mm";
  const botao = (texto, click, pai, classe = "") => {
    const a = document.createElement("button");
    a.textContent = texto;
    a.onclick = click;
    if (classe) a.className = classe;
    pai.append(a);
    return a;
  };
  function pressionado(node, ativo) {
    node.setAttribute("aria-pressed", String(!!ativo));
  }
  function selecionar(grupo, atributo, valor) {
    for (const b of $(grupo).querySelectorAll("button")) pressionado(b, b.dataset[atributo] === valor);
  }
  function contem(f, p) {
    const l = f.limites;
    const lados = l.map(([a, b], i) => {
      const [c, d] = l[(i + 1) % 4];
      return (c - a) * (p[1] - b) - (d - b) * (p[0] - a);
    });
    return lados.every((v) => v >= 0) || lados.every((v) => v <= 0);
  }
  function escolherFoto(face, n) {
    if (!fotos[n] || fotos[n].face !== face) return;
    e[face] = Number(n);
    $("foto" + face).value = String(n);
    const img = $("img" + face);
    if (img.dataset.n === String(n)) return;
    img.dataset.n = n;
    img.width = fotos[n].w;
    img.height = fotos[n].h;
    img.alt = (face === "F" ? "Frente" : "Verso alinhado") + " na foto " + dois(n);
    img.src = fotos[n].url;
  }
  function matriz(face) {
    // A homografia usa o centro do primeiro pixel como origem. CSS usa seu canto.
    const [a, b, c, d, f, k, h, i, j] = fotos[e[face]].m;
    const [tx, ty] = tela([0, 0]),
      s = e.esc,
      w = j - (h + i) / 2;
    const m = [
      s * a + tx * h,
      s * d + ty * h,
      0,
      h,
      s * b + tx * i,
      s * f + ty * i,
      0,
      i,
      0,
      0,
      1,
      0,
      s * (c - (a + b) / 2) + tx * w,
      s * (k - (d + f) / 2) + ty * w,
      0,
      w,
    ];
    // Em alguns navegadores a leitura rápida de decimais trunca os coeficientes
    // de perspectiva na sétima casa. A notação científica preserva a precisão.
    $("img" + face).style.transform = "matrix3d(" + m.map((v) => v.toExponential(15)).join(",") + ")";
  }
  function ajustar(x, y, w, h) {
    e.x = x;
    e.y = y;
    e.esc = Math.min(e.w / w, e.h / h);
  }
  function limitar() {
    e.esc = minmax(e.esc, Math.min(e.w / 144, e.h / 104), 250);
    e.x = minmax(e.x, -2, 102);
    e.y = minmax(e.y, -2, 77);
  }
  function ampliar(fator, ponto = [e.w / 2, e.h / 2]) {
    const alvo = mm(ponto);
    e.esc *= fator;
    limitar();
    const agora = mm(ponto);
    e.x += alvo[0] - agora[0];
    e.y += alvo[1] - agora[1];
    mover();
  }
  function mover() {
    e.foco = "livre";
    limitar();
    pintar();
  }
  function reenquadrar() {
    if (e.foco === "inicio") ajustar(18.7, 60.6, 26.5, 15.8);
    if (e.foco === "toda") ajustar(50, 37.5, 106, 81);
    if (e.foco === "foto") {
      const lim = fotos[e.B].limites;
      const xs = lim.map((p) => p[0]),
        ys = lim.map((p) => p[1]);
      const x1 = Math.max(0, Math.min(...xs)),
        y1 = Math.max(0, Math.min(...ys));
      const x2 = Math.min(100, Math.max(...xs)),
        y2 = Math.min(75, Math.max(...ys));
      ajustar((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1 + 3, y2 - y1 + 3);
    }
    if (e.foco === "detalhe") {
      const k = e.atual;
      const m = marcas[k] || pinos[k] || pecas[k] || isoladas[k];
      const [x, y] = m.p;
      if (k === "G") ajustar(14.8, 59.88, 10.9, 8.1);
      else if (k === "H") ajustar(26.7, 60.3, 12.3, 10);
      else if (pecas[k]) {
        ajustar(x, y, Math.max(14, m.largura * 1.65 + 4), Math.max(10.8, m.altura * 1.55 + 4));
      } else ajustar(x, y, marcas[k] ? 12 : 13.8, 9.4);
    }
    limitar();
    pintar();
  }
  function tam() {
    const antes = e.w;
    e.w = vista.clientWidth;
    e.h = vista.clientHeight;
    if (!e.w || !e.h) return;
    const px = Math.min(devicePixelRatio, 2.5);
    grafico.width = Math.round(e.w * px);
    grafico.height = Math.round(e.h * px);
    g.setTransform(grafico.width / e.w, 0, 0, grafico.height / e.h, 0, 0);
    if (e.foco === "livre" && antes) e.esc *= e.w / antes;
    reenquadrar();
  }
  function traco(pts, color, l = 2, dash = [], borda = true) {
    if (!pts.length) return;
    g.save();
    g.beginPath();
    g.lineJoin = "round";
    g.lineCap = "round";
    g.moveTo(...pts[0]);
    for (const p of pts.slice(1)) g.lineTo(...p);
    g.setLineDash(dash);
    if (borda) {
      g.strokeStyle = "#061321b0";
      g.lineWidth = l + 2;
      g.stroke();
    }
    g.strokeStyle = color;
    g.lineWidth = l;
    g.stroke();
    g.restore();
  }
  function anel([x, y], r, color, larg = 2, fundo = "") {
    g.save();
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    if (fundo) {
      g.fillStyle = fundo;
      g.fill();
    }
    g.lineWidth = larg + 2;
    g.strokeStyle = "#09232ba8";
    g.stroke();
    g.lineWidth = larg;
    g.strokeStyle = color;
    g.stroke();
    g.restore();
  }
  function cruz([x, y], r, color) {
    traco(
      [
        [x - r, y],
        [x + r, y],
      ],
      color,
      1.5,
    );
    traco(
      [
        [x, y - r],
        [x, y + r],
      ],
      color,
      1.5,
    );
  }
  function faceVisivel(face) {
    if (e.modo === "corte") return face === "B" ? e.corte > 0 : e.corte < 1;
    return face === "B" ? e.corte > 0.015 : e.corte < 0.985;
  }
  function comparar(face) {
    if (!faceVisivel(face)) return;
    g.save();
    const corte = e.corte * e.w;
    if (e.modo === "corte") {
      g.beginPath();
      if (face === "B") g.rect(0, 0, corte, e.h);
      else g.rect(corte, 0, e.w - corte, e.h);
      g.clip();
    } else {
      g.globalAlpha = Math.min(1, 1.75 * (face === "B" ? e.corte : 1 - e.corte));
    }
    if (e.camada === "foto") {
      for (const f of faixas)
        if (f.face === face) {
          traco(f.p.map(tela), cor.foto, minmax(e.esc * 0.07, 2, 4));
        }
    } else {
      const mod = e.camada === "alt" ? dadosAlt : rotas;
      for (const [lado, rede, , p, q, origem] of mod.tracks) {
        if (lado !== face || !(cor[rede] || rede === e.rede)) continue;
        const estilo = origem === "foto" ? [] : origem === "manual" ? [8, 6] : [1, 5];
        traco([tela(p), tela(q)], cor[rede] || cor.outra, minmax(e.esc * 0.085, 2.2, 4), estilo);
      }
      for (const [x, y, rede, t] of mod.vias) {
        if (cor[rede] || e.rede === rede)
          anel(tela([x, y]), minmax((e.esc * t) / 2, 3, 32), cor[rede] || cor.outra);
      }
      if (e.rede)
        for (const [k, p] of Object.entries(pinos)) {
          if (p.rede === e.rede && (p.furo || pecas[k.split(".")[0]].face === face))
            anel(tela(p.p), minmax(0.28 * e.esc, 3, 18), cor[e.rede] || cor.outra, 1.4);
        }
    }
    if ($("originais").checked)
      for (const p of Object.values(centros[e[face]] || {})) {
        cruz(tela(p), 7, face === "F" ? cor.foto : cor.G_PRI);
      }
    if (face === "B" && $("perfis").checked && e.atual === "G" && eixos[e.B]) {
      const { p, y } = eixos[e.B];
      traco(
        [
          [13.45, y[0]],
          [16.7, y[1]],
        ].map(tela),
        cor.G_PRI,
        1.8,
        [4, 4],
      );
      for (const a of p) anel(tela(a), 1.3, cor.claro, 0.6, cor.escuro);
      for (const k of ["XSM2.1", "XSM1.2"]) {
        const y0 = pinos[k].p[1];
        traco(
          [
            [12.77, y0],
            [13.8, y0],
          ].map(tela),
          cor.claro,
          1.45,
        );
        if (e.esc > 40) {
          const [x, y] = tela([12.77, y0]);
          g.fillStyle = cor.escuro;
          g.fillRect(x - 68, y - 11, 61, 22);
          g.font = "12px Plex, monospace";
          g.textBaseline = "middle";
          g.textAlign = "center";
          g.fillStyle = cor.claro;
          g.fillText(k, x - 37, y + 0.3);
        }
      }
    }
    g.restore();
  }
  function pontos() {
    e.hits = [];
    if (!$("marcas").checked) return;
    const lista = Object.keys(marcas).sort((a, b) => Number(b === e.atual) - Number(a === e.atual));
    const ocupados = [];
    for (const tag of lista) {
      const m = marcas[tag],
        p = tela(m.p),
        [x, y] = p,
        ativa = tag === e.atual;
      if (x < 0 || x > e.w || y < 0 || y > e.h || (!ativa && (e.esc < 9 || y > e.h - 36 || y < 8))) continue;
      const r = ativa ? 12 : 10;
      const d = minmax(e.esc * 0.84, 24, 46);
      const [dx, dy] = m.offset;
      const a = Math.atan2(dy, dx);
      let q;
      for (const giro of [0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, Math.PI]) {
        const b = [x + d * Math.cos(a + giro), y + d * Math.sin(a + giro)];
        if (b[0] < r + 3 || b[1] < r + 3 || b[0] > e.w - r - 3 || b[1] > e.h - r - 3) continue;
        if (b[1] > e.h - 56 && (b[0] < 154 || b[0] > e.w - 176)) continue;
        if (e.modo === "corte" && Math.abs(b[0] - e.corte * e.w) < 14) continue;
        if (ocupados.some((o) => dist(o, b) < 25)) continue;
        if (lista.some((t) => t !== tag && dist(tela(marcas[t].p), b) < 17)) continue;
        q = b;
        break;
      }
      if (!q && !ativa) continue;
      if (!q) q = [minmax(x + d, r + 3, e.w - r - 3), minmax(y + d, r + 3, e.h - r - 3)];
      ocupados.push(q, p);
      const tonal = ativa ? cor.G_PRI : cor.claro;
      const radio = minmax(e.esc * 0.33, 4, 13);
      if (d > radio + r) {
        const len = dist(q, p) || 1;
        traco([p.map((v, i) => v + ((q[i] - v) * radio) / len), q], tonal, 1.2);
      }
      anel(p, radio, tonal, ativa ? 2.4 : 1.4);
      anel(q, r, tonal, 1.25, ativa ? tonal : cor.escuro);
      g.font = "bold 12px Plex, monospace";
      g.textBaseline = "middle";
      g.textAlign = "center";
      g.fillStyle = ativa ? cor.escuro : cor.claro;
      g.fillText(tag, q[0], q[1] + 0.7);
      e.hits.push({ q, p, tag });
    }
  }
  function selecionarAlvo() {
    const k = e.atual,
      peca = pecas[k],
      pin = pinos[k];
    if (isoladas[k]) {
      anel(tela(isoladas[k].p), (isoladas[k].diametro * e.esc) / 2, cor.G_PRI, 2.2);
      return;
    }
    if (!peca && !pin) return;
    if (pin) {
      const [x, y] = tela(pin.p),
        r = minmax((0.23 + pin.furo / 2) * e.esc, 9, 45);
      anel([x, y], r, cor.G_PRI, 2.5);
      for (let i = 0; i < 4; i++) {
        const a = (Math.PI / 2) * i;
        traco(
          [r, r + 8].map((d) => [x + d * Math.cos(a), y + d * Math.sin(a)]),
          cor.G_PRI,
          2,
        );
      }
    } else {
      const w = peca.largura / 2 + 0.22,
        h = peca.altura / 2 + 0.22;
      const a = (peca.angulo * Math.PI) / 180,
        c = Math.cos(a),
        s = Math.sin(a);
      const arr = [
        [-w, -h],
        [w, -h],
        [w, h],
        [-w, h],
        [-w, -h],
      ].map(([x, y]) => tela([peca.p[0] + x * c - y * s, peca.p[1] + x * s + y * c]));
      traco(arr, cor.G_PRI, 2.2, [7, 5]);
      for (const [ref, p] of Object.entries(pinos))
        if (ref.startsWith(k + "."))
          anel(tela(p.p), minmax((p.furo || 0.6) * e.esc * 0.35, 3, 16), cor.claro, 1.3);
    }
  }
  function medir() {
    const m = $("medida");
    m.hidden = !e.regua;
    if (!e.regua) return;
    for (const p of e.med) cruz(tela(p), 7, cor.claro);
    m.textContent = e.med.length ? "Marque o segundo ponto" : "Marque o primeiro ponto";
    if (e.med.length === 2) {
      traco(e.med.map(tela), cor.claro, 1.8, [6, 4]);
      m.textContent = "≈ " + fmt(dist(...e.med)) + " mm";
    }
  }
  function pintar() {
    matriz("B");
    matriz("F");
    const corte = e.modo === "corte";
    $("faceB").style.clipPath = corte ? "inset(0 " + (100 - 100 * e.corte) + "% 0 0)" : "none";
    $("faceB").style.opacity = corte ? 1 : e.corte;
    $("linha").hidden = !corte || e.corte === 0 || e.corte === 1;
    $("linha").style.left = 100 * e.corte + "%";
    $("corte").value = Math.round(1000 * e.corte);
    $("corte").setAttribute("aria-valuetext", fmt(e.corte * 100, 1) + "% do verso");
    const fora = faceVisivel("B") && !contem(fotos[e.B], [e.x, e.y]);
    $("alerta").hidden = !fora;
    if (fora) $("fora").textContent = "Centro fora da foto " + dois(e.B);
    g.clearRect(0, 0, e.w, e.h);
    e.hits = [];
    if (!e.oculto) {
      comparar("F");
      comparar("B");
      pontos();
      selecionarAlvo();
    }
    medir();
    const barra =
      [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50].filter((mm) => mm * e.esc <= Math.min(108, e.w * 0.23)).pop() ||
      0.1;
    $("barra").style.width = barra * e.esc + "px";
    $("tamanho").textContent = fmt(barra, barra < 1 ? 1 : 0) + " mm";
    $("coords").textContent = coord([e.x, e.y]);
  }

  function atualizarLegenda() {
    const box = $("legenda");
    box.replaceChildren();
    const item = (nome, classe = "") => {
      const a = document.createElement("span"),
        i = document.createElement("i");
      a.className = "item";
      i.className = classe;
      a.append(i, nome);
      box.append(a);
    };
    const msg = $("interpretacao");
    if (e.oculto) {
      msg.textContent = "Desenho oculto. Use F ou escolha um traçado para exibi-lo.";
      return;
    }
    if (e.camada === "foto") {
      item("Faixa visível");
      msg.textContent = "Cinco trechos identificados nas fotos. A linha termina onde a cola encobre a pista.";
    } else {
      item("CS_PRI · corrente", "azul");
      item("G_PRI · porta", "laranja");
      if (e.rede && !cor[e.rede]) item(e.rede, "rosa");
      item("Foto", "solido");
      item("Manual", "tracejado");
      item("Calculado", "pontilhado");
      msg.textContent =
        e.camada === "r09"
          ? "Na R09, o caminho da porta passa a 0,14 mm de G. A outra via de sinal fica ao lado de XSM2."
          : "A variante atribui G e H à leitura de corrente. Os 6,84 mm sob a cola e a rota da porta são hipóteses.";
    }
  }
  function desenho(esconder) {
    e.oculto = esconder;
    pressionado($("ocultar"), esconder);
    $("ocultar").title = (esconder ? "Exibir" : "Ocultar") + " o desenho (F)";
    $("ocultar").setAttribute("aria-label", $("ocultar").title);
    atualizarLegenda();
    pintar();
  }
  function camada(k) {
    e.camada = k;
    selecionar("camadas", "camada", k);
    desenho(false);
  }
  function modo(k) {
    e.modo = k;
    selecionar("modo", "modo", k);
    if (e.corte === 0 || e.corte === 1) e.corte = 0.5;
    pintar();
  }
  function exibirPerfis() {
    const area = $("amostras"),
      ativa = e.atual === "G" && $("perfis").checked;
    area.hidden = !ativa;
    if (!ativa) return;
    const a = eixos[e.B];
    if (!a) {
      area.textContent = "Use o verso 07, 08, 18, 20 ou 21 para ver os perfis.";
      return;
    }
    area.textContent =
      "Foto " +
      dois(e.B) +
      " · " +
      a.p.length +
      " centros. Em X 13,45 mm, o prolongamento pontilhado chega a Y " +
      fmt(a.y[0]) +
      " mm. Compare com as linhas de XSM2 (58,02) e XSM1 (59,14).";
  }
  function detalhes() {
    const k = e.atual,
      tag = marcas[k],
      p = pinos[k],
      ref = k.split(".")[0],
      obj = pecas[ref];
    const relacionados = $("relacionados");
    relacionados.replaceChildren();
    const link = (id, nome = id) => botao(nome, () => ir(id), relacionados);
    const microLink = (id) => botao("Foto " + id, () => microscopio(id), relacionados, "micro");
    for (const b of $("letras").children) pressionado(b, b.textContent === k);
    $("analise").hidden = k !== "G";
    e.rede = p?.rede || "";
    if (tag) {
      $("rotulo").textContent = "PONTO " + k + "  /  PRIMÁRIO";
      $("titulo").textContent = tag.titulo;
      $("xy").textContent = coord(tag.p);
      $("nota").textContent = tag.nota;
      vizinhos[k].forEach((id) => link(id, marcas[id] ? "Ponto " + id : id));
    } else if (isoladas[k]) {
      $("rotulo").textContent = "VERSO  /  REFERÊNCIA ÓPTICA";
      $("titulo").textContent = k + " · Borda";
      $("xy").textContent = coord(isoladas[k].p);
      $("nota").textContent =
        "Marca circular na borda sem atribuição. Não há terminal ou rede associados no modelo.";
    } else {
      const local = obj.face === "B" ? "VERSO" : "FRENTE";
      $("rotulo").textContent = p
        ? "TERMINAL  /  " + p.vinculo.toUpperCase()
        : local + "  /  " + obj.estado.toUpperCase();
      $("titulo").textContent = p
        ? [k, p.solda, fios[k]].filter(Boolean).join(" · ")
        : [k, obj.valor].filter((t) => t && t !== "-").join(" · ");
      $("xy").textContent = coord((p || obj).p);
      if (p) {
        $("nota").textContent = [
          descFios[k],
          p.rede
            ? "Rede proposta no modelo\u00a0· " + p.rede + "."
            : "Sem rede atribuída. A continuidade permanece em aberto.",
          obj.nota,
        ]
          .filter(Boolean)
          .join(" ");
        link(ref, "Ver " + ref);
      } else {
        $("nota").textContent =
          obj.nota ||
          obj.bloco.replace(/^\d+\s+/, "") +
            ". " +
            (obj.estado === "ilha livre"
              ? "O local aparece sem peça na fotografia."
              : "Posição aproximada conforme o inventário da placa.");
      }
      for (const [id, m] of Object.entries(micro)) if (m.refs.includes(ref)) microLink(id);
      for (const [id, pino] of Object.entries(pinos)) {
        if ((!p && id.startsWith(ref + ".")) || (p && p.rede && pino.rede === p.rede && id !== k))
          link(id, [id, pino.solda].filter(Boolean).join(" · "));
      }
    }
    const est = estatistica;
    const local = tag
      ? tag.erro !== null
        ? "Em " + k + ", diferença de " + fmt(tag.erro) + " mm. "
        : "Centro marcado só " + (tag.nF ? "na frente" : "no verso") + ". "
      : "";
    $("erro").textContent =
      local +
      "Nos " +
      est.n +
      " pontos em comum, a diferença mediana é " +
      fmt(est.mediana) +
      " mm e a máxima é " +
      fmt(est.max) +
      " mm.";
    atualizarLegenda();
    exibirPerfis();
    $("leitura").parentElement.scrollTop = 0;
  }
  function usarRegua(v) {
    e.regua = v;
    e.med = [];
    vista.classList.toggle("medindo", v);
    pressionado($("regua"), v);
    pintar();
  }
  function ir(k, inicio = false, hash = true) {
    if (
      !Object.hasOwn(marcas, k) &&
      !Object.hasOwn(pecas, k) &&
      !Object.hasOwn(pinos, k) &&
      !Object.hasOwn(isoladas, k)
    )
      return;
    e.atual = k;
    e.foco = inicio ? "inicio" : "detalhe";
    e.med = [];
    $("perfis").checked = false;
    if (inicio) {
      e.corte = 0.52;
      e.modo = "corte";
      e.camada = "foto";
      $("marcas").checked = true;
      $("originais").checked = false;
      selecionar("camadas", "camada", "foto");
      selecionar("modo", "modo", "corte");
      escolherFoto("F", 12);
      escolherFoto("B", 8);
    } else if (marcas[k]) {
      const m = marcas[k];
      $("marcas").checked = true;
      escolherFoto("F", m.frente);
      escolherFoto("B", m.verso);
      e.corte = k === "G" ? 0.81 : k === "H" ? 0.32 : m.nF > m.nB ? 0.35 : 0.66;
    } else {
      const obj = pecas[k.split(".")[0]],
        alvo = pinos[k] || obj || isoladas[k];
      const x = alvo.p[0],
        b = x < 42 ? 8 : x > 46 && x < 89 ? 9 : 7;
      escolherFoto("F", 12);
      escolherFoto("B", contem(fotos[b], alvo.p) ? b : 7);
      e.corte = pinos[k] || isoladas[k] || obj.face === "B" ? 0.7 : 0.28;
    }
    if (e.modo === "fusao") e.corte = 0.5;
    if (hash) {
      const fragmento = inicio ? "" : "#" + encodeURIComponent(k);
      try {
        history.replaceState(null, "", location.href.split("#")[0] + fragmento);
      } catch {
        /* Leitores de arquivo restritos preservam a URL. */
      }
    }
    if (e.regua) usarRegua(false);
    desenho(false);
    detalhes();
    reenquadrar();
    if (matchMedia("(max-width:840px)").matches && vista.getBoundingClientRect().top < -80)
      $("mesa").scrollIntoView({ block: "start" });
  }
  function porHash() {
    let nome;
    try {
      nome = decodeURIComponent(location.hash.slice(1)).trim().toUpperCase();
    } catch {
      nome = "";
    }
    const achou = buscaveis.find((r) => r.id === nome || r.apelidos.includes(nome));
    if (achou) {
      ir(achou.id, false, false);
      if (Object.hasOwn(micro, nome)) microscopio(nome);
    } else ir("G", true, false);
  }
  const buscaveis = [];
  function adicionar(id, sub, apelidos = [], mais = "") {
    const chaves = apelidos.filter(Boolean);
    buscaveis.push({ id, sub, apelidos: chaves, texto: normal([id, sub, ...chaves, mais].join(" ")) });
  }
  function normal(t) {
    return t
      .toUpperCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .trim();
  }
  for (const [id, t] of Object.entries(isoladas)) adicionar(id, t.nota);
  for (const [id, t] of Object.entries(marcas)) adicionar(id, t.titulo, ["PONTO " + id]);
  for (const [id, p] of Object.entries(pecas)) {
    const imgs = Object.keys(micro).filter((k) => micro[k].refs.includes(id));
    adicionar(id, p.valor && p.valor !== "-" ? p.valor : p.estado, imgs, p.nota);
  }
  for (const [id, p] of Object.entries(pinos))
    adicionar(
      id,
      [fios[id], p.solda, p.rede || "em aberto"].filter(Boolean).join(" · "),
      [fios[id], p.solda],
      descFios[id] || "",
    );
  const consulta = $("consulta"),
    sugestoes = $("sugestoes");
  let lista = [],
    pos = 0;
  function fecharBusca(limpar = false) {
    sugestoes.hidden = true;
    consulta.setAttribute("aria-expanded", "false");
    consulta.removeAttribute("aria-activedescendant");
    if (limpar) consulta.value = "";
  }
  function escolher(s) {
    const q = normal(consulta.value);
    fecharBusca(true);
    consulta.blur();
    ir(s.id);
    if (Object.hasOwn(micro, q)) microscopio(q);
  }
  function realcar() {
    for (let i = 0; i < lista.length; i++)
      sugestoes.children[i].setAttribute("aria-selected", String(i === pos));
    if (lista.length) {
      consulta.setAttribute("aria-activedescendant", "opcao" + pos);
      const o = sugestoes.children[pos];
      if (o.offsetTop < sugestoes.scrollTop) sugestoes.scrollTop = o.offsetTop;
      else if (o.offsetTop + o.offsetHeight > sugestoes.scrollTop + sugestoes.clientHeight)
        sugestoes.scrollTop = o.offsetTop + o.offsetHeight - sugestoes.clientHeight;
    } else consulta.removeAttribute("aria-activedescendant");
  }
  function buscar() {
    const q = normal(consulta.value);
    if (!q) {
      fecharBusca();
      return;
    }
    const pontos = (r) =>
      r.id === q
        ? 0
        : r.apelidos.includes(q)
          ? 1
          : r.id.startsWith(q)
            ? 2
            : r.apelidos.some((t) => t.startsWith(q))
              ? 3
              : normal(r.sub).includes(q)
                ? 4
                : 5;
    lista = buscaveis
      .filter((r) => r.texto.includes(q))
      .sort(
        (a, b) =>
          pontos(a) - pontos(b) ||
          a.id.length - b.id.length ||
          a.id.localeCompare(b.id, "pt-BR", { numeric: true }),
      )
      .slice(0, 18);
    pos = 0;
    sugestoes.replaceChildren();
    sugestoes.hidden = false;
    consulta.setAttribute("aria-expanded", "true");
    if (!lista.length) {
      const t = document.createElement("p");
      t.textContent = "Nenhum resultado. Tente XQ1 ou T1_WHITE.";
      sugestoes.append(t);
    }
    lista.forEach((op, i) => {
      const d = document.createElement("div");
      d.id = "opcao" + i;
      d.setAttribute("role", "option");
      const a = document.createElement("strong"),
        b = document.createElement("span");
      a.textContent = op.id;
      b.textContent = op.sub;
      d.append(a, b);
      d.onmousedown = (ev) => ev.preventDefault();
      d.onclick = () => escolher(op);
      sugestoes.append(d);
    });
    realcar();
  }
  consulta.oninput = buscar;
  consulta.onfocus = buscar;
  consulta.onclick = buscar;
  consulta.onkeydown = (ev) => {
    if (ev.key === "Escape") {
      ev.preventDefault();
      fecharBusca(true);
      consulta.blur();
    } else if (!sugestoes.hidden && lista.length) {
      if (ev.key === "Enter") {
        ev.preventDefault();
        escolher(lista[pos]);
      }
      if (["ArrowDown", "ArrowUp"].includes(ev.key)) {
        ev.preventDefault();
        pos = (pos + (ev.key === "ArrowDown" ? 1 : -1) + lista.length) % lista.length;
        realcar();
      }
    }
  };
  document.addEventListener("pointerdown", (ev) => {
    if (!$("busca").contains(ev.target)) fecharBusca();
  });
  document.addEventListener("focusin", (ev) => {
    if (!$("busca").contains(ev.target)) fecharBusca();
  });
  function microscopio(k) {
    const m = micro[k];
    $("ampliada").src = m.url;
    $("ampliada").alt = k + " · " + m.texto;
    $("microLista").value = k;
    $("microRefs").replaceChildren();
    for (const id of m.refs)
      botao(
        "Ver " + id + " na placa",
        () => {
          $("micro").close();
          ir(id);
        },
        $("microRefs"),
      );
    $("inscricao").textContent = m.texto;
    $("microNota").textContent = m.nota;
    if (!$("micro").open) $("micro").showModal();
  }
  function mudarMicro(delta) {
    const l = $("microLista");
    microscopio(l.options[(l.selectedIndex + delta + l.length) % l.length].value);
  }
  for (const id of Object.keys(micro))
    $("microLista").add(new Option(id + " · " + micro[id].refs.join(" e "), id));
  $("microLista").onchange = (ev) => microscopio(ev.target.value);
  $("anterior").onclick = () => mudarMicro(-1);
  $("proxima").onclick = () => mudarMicro(1);
  $("abrirMicro").onclick = () =>
    microscopio(Object.keys(micro).find((k) => micro[k].refs.includes(e.atual.split(".")[0])) || "M14");
  $("ajuda").onclick = () => $("instrucoes").showModal();
  for (const d of document.querySelectorAll("dialog")) {
    d.querySelector(".fechar").onclick = () => d.close();
    d.addEventListener("click", (ev) => {
      if (ev.target === d) {
        const r = d.getBoundingClientRect();
        if (ev.clientX < r.left || ev.clientY < r.top || ev.clientX > r.right || ev.clientY > r.bottom)
          d.close();
      }
    });
  }

  const toques = new Map();
  let gesto = null;
  function local(ev) {
    const rect = vista.getBoundingClientRect();
    return [ev.clientX - rect.left, ev.clientY - rect.top];
  }
  function divisao(parte) {
    e.corte = minmax(parte, 0, 1);
    pintar();
  }
  function regiao(p) {
    return e.hits.find((h) => dist(h.q, p) < 15 || dist(h.p, p) < 10)?.tag;
  }
  function pinça() {
    const [a, b] = toques.values();
    return { meio: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], d: dist(a, b) };
  }
  vista.onpointerdown = (ev) => {
    if (ev.button !== 0 || $("alerta").contains(ev.target)) return;
    ev.preventDefault();
    vista.focus({ preventScroll: true });
    vista.setPointerCapture(ev.pointerId);
    const p = local(ev);
    toques.set(ev.pointerId, p);
    if (toques.size === 1) {
      const cortar = $("linha").contains(ev.target) && !e.regua;
      gesto = { tipo: cortar ? "corte" : "arrasto", origem: p, pos: p, andou: false };
    } else if (toques.size === 2) {
      const { meio, d } = pinça();
      gesto = { tipo: "pinca", esc: e.esc, d: Math.max(1, d), ponto: mm(meio) };
    }
  };
  vista.onpointermove = (ev) => {
    const p = local(ev);
    if (!toques.has(ev.pointerId)) {
      $("coords").textContent = coord(mm(p));
      vista.classList.toggle("marcavel", !e.regua && !!regiao(p));
      return;
    }
    toques.set(ev.pointerId, p);
    if (!gesto) return;
    if (gesto.tipo === "corte") {
      divisao(p[0] / e.w);
      return;
    }
    if (gesto.tipo === "pinca") {
      if (toques.size !== 2) return;
      const { meio, d } = pinça();
      e.esc = (gesto.esc * d) / gesto.d;
      limitar();
      e.x = gesto.ponto[0] - (meio[0] - e.w / 2) / e.esc;
      e.y = gesto.ponto[1] - (meio[1] - e.h / 2) / e.esc;
      mover();
      return;
    }
    if (!gesto.andou && dist(gesto.origem, p) < 4) return;
    gesto.andou = true;
    vista.classList.add("movendo");
    e.x -= (p[0] - gesto.pos[0]) / e.esc;
    e.y -= (p[1] - gesto.pos[1]) / e.esc;
    gesto.pos = p;
    mover();
    $("coords").textContent = coord(mm(p));
  };
  function finalizar(ev) {
    if (!toques.has(ev.pointerId)) return;
    const p = local(ev);
    toques.delete(ev.pointerId);
    if (ev.type === "pointerup" && gesto?.tipo === "arrasto" && !gesto.andou) {
      if (e.regua) {
        if (e.med.length >= 2) e.med = [];
        e.med.push(mm(p));
        pintar();
      } else {
        const t = regiao(p);
        if (t) ir(t);
      }
    }
    if (toques.size === 1 && gesto?.tipo === "pinca") {
      const ultimo = toques.values().next().value;
      gesto = { tipo: "arrasto", origem: ultimo, pos: ultimo, andou: true };
    }
    if (!toques.size) {
      gesto = null;
      vista.classList.remove("movendo");
    }
  }
  for (const tipo of ["pointerup", "pointercancel", "lostpointercapture"])
    vista.addEventListener(tipo, finalizar);
  vista.onpointerleave = () => {
    $("coords").textContent = coord([e.x, e.y]);
  };
  vista.addEventListener(
    "wheel",
    (ev) => {
      ev.preventDefault();
      ampliar(Math.exp(minmax(-ev.deltaY * (ev.deltaMode === 1 ? 0.055 : 0.0016), -0.45, 0.45)), local(ev));
    },
    { passive: false },
  );
  for (const [id, f] of Object.entries(fotos)) $("foto" + f.face).add(new Option(dois(id), id));
  for (const face of ["F", "B"]) {
    $("foto" + face).onchange = (ev) => {
      escolherFoto(face, ev.target.value);
      exibirPerfis();
      pintar();
    };
  }
  for (const [tag, ref] of Object.entries(marcas)) {
    const b = botao(tag, () => ir(tag), $("letras"));
    b.title = ref.titulo;
    b.setAttribute("aria-label", tag + " · " + ref.titulo);
  }
  for (const b of document.querySelectorAll("[data-camada]")) b.onclick = () => camada(b.dataset.camada);
  for (const b of document.querySelectorAll("[data-modo]")) b.onclick = () => modo(b.dataset.modo);
  $("mais").onclick = () => ampliar(1.4);
  $("menos").onclick = () => ampliar(1 / 1.4);
  $("soF").onclick = () => divisao(0);
  $("soB").onclick = () => divisao(1);
  $("corte").oninput = (ev) => divisao(ev.target.valueAsNumber / 1000);
  $("regua").onclick = () => usarRegua(!e.regua);
  $("ocultar").onclick = () => desenho(!e.oculto);
  $("marcas").onchange = $("originais").onchange = () => desenho(false);
  $("perfis").onchange = () => {
    if ($("perfis").checked) {
      if (!eixos[e.B]) escolherFoto("B", 8);
      e.foco = "detalhe";
      e.corte = 1;
      camada("foto");
      reenquadrar();
    }
    exibirPerfis();
    pintar();
  };
  $("repor").onclick = () => ir("G", true);
  $("voltar").onclick = () => ir(e.atual);
  $("toda").onclick = () => {
    escolherFoto("B", 7);
    escolherFoto("F", 1);
    e.foco = "toda";
    e.corte = 0.5;
    $("perfis").checked = false;
    exibirPerfis();
    reenquadrar();
  };
  $("centrarFoto").onclick = () => {
    e.foco = "foto";
    e.corte = 1;
    reenquadrar();
  };
  window.addEventListener("hashchange", porHash);
  window.addEventListener("keydown", (ev) => {
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
    const campo = ev.target.tagName;
    const k = ev.key.toLowerCase();
    if (document.querySelector("dialog[open]")) {
      if ($("micro").open && campo !== "SELECT" && ["arrowright", "arrowleft"].includes(k)) {
        ev.preventDefault();
        mudarMicro(k === "arrowright" ? 1 : -1);
      }
      return;
    }
    if (ev.target === consulta || campo === "SELECT") return;
    if (k === "/") {
      ev.preventDefault();
      consulta.focus();
      consulta.select();
      return;
    }
    if (ev.target === $("corte") && (k.startsWith("arrow") || k === "home" || k === "end")) return;
    if (k === "?") $("ajuda").click();
    else if (["1", "2", "3"].includes(k)) camada(["foto", "r09", "alt"][Number(k) - 1]);
    else if (["+", "=", "-"].includes(k)) ampliar(k === "-" ? 1 / 1.35 : 1.35);
    else if (k === "f") desenho(!e.oculto);
    else if (k === "m") usarRegua(!e.regua);
    else if (k === "escape" && e.regua) usarRegua(false);
    else if (k === "0") $("repor").click();
    else if (k === "home") $("toda").click();
    else if (k.startsWith("arrow")) {
      const x = Number(k === "arrowright") - Number(k === "arrowleft"),
        y = Number(k === "arrowdown") - Number(k === "arrowup");
      if (ev.shiftKey && x) divisao(e.corte + 0.05 * x);
      else {
        e.x += (38 * x) / e.esc;
        e.y += (38 * y) / e.esc;
        mover();
      }
    } else return;
    ev.preventDefault();
  });
  tam();
  porHash();
  new ResizeObserver(tam).observe(vista);
  document.fonts.ready.then(pintar);
})();
