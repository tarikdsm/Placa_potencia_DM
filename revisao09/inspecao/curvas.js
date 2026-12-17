/* Curvas do ngspice. O cursor usa o instante de uma amostra real do CSV. */
const experiencias = {
  carga: {
    nome: 'Degrau de carga',
    arquivos: { degrau_nominal: '127 V', degrau_rede230: '230 V' },
    unidade: 'ms',
    grupo: [
      ['out22', 'Saída de 22 V', 'V', 3],
      ['out54', 'Saída de 54 V', 'V', 3],
    ],
    texto:
      'Aos 1,5 ms, a carga da saída de 54 V passa de 180 Ω a 108 Ω. A demanda sobe de 0,30 para 0,50 A. Observe a queda de tensão e a recuperação.',
    nota: 'O modelo usa controles substitutos com referências de 22 e 54 V e capacitores inicialmente carregados.',
    refs: ['J3', 'XJ2', 'PU1'],
    inicio: 1.95,
  },
  ponte: {
    nome: 'Entrada e filtro',
    arquivos: {
      ac127: '127 V · 101 µF · 30 W',
      ac68: '127 V · 68 µF · 30 W',
      ac42: '127 V · 101 µF · 42 W',
      ac230: '230 V · 101 µF · 30 W',
    },
    unidade: 'ms',
    grupo: [
      ['rede', 'Tensão da rede', 'V', 1],
      ['bus', 'Barramento', 'V', 2],
    ],
    texto:
      'Os capacitores recebem pulsos de corrente perto de cada pico retificado. Entre esses instantes, a carga retira energia. Mude a capacitância e observe a ondulação no barramento.',
    nota: 'Carga de potência constante. O caso de 230 V usa 50 Hz, os demais usam 60 Hz. A associação dos dois capacitores é proposta.',
    refs: ['XBR1', 'XC1', 'XC2'],
  },
  fio: {
    nome: 'Fio preto de T1',
    arquivos: { fly_nominal: '127 V', fly_rede230: '230 V' },
    unidade: 'µs',
    grupo: [
      ['gate', 'Comando de XQ1', '', 2],
      ['ret-sw', 'Fio preto em relação a SEC', 'V', 2],
    ],
    texto:
      'Enquanto XQ1 conduz, o preto sobe e D6 bloqueia. Com a chave aberta, a condução de D6 aproxima o preto de uma queda de diodo abaixo do retorno secundário.',
    nota: 'A referência de tensão do gráfico inferior é o retorno do secundário. O comando do primário é adimensional, de 0 a 1.',
    refs: ['T1', 'D6', 'XQ1'],
  },
  dreno: {
    nome: 'Pico no dreno',
    arquivos: { pico_nominal: '3,34 µH', pico_limite: '25 µH' },
    unidade: 'µs',
    grupo: [['dreno', 'Tensão no dreno de XQ1', 'V', 2]],
    texto:
      'A abertura da chave deixa energia na indutância de dispersão. Compare a média das amostras da Semitel com o limite da ficha, mantendo 127 V na entrada.',
    nota: 'A origem do tempo indica a abertura da chave. As capacitâncias parasitas e o circuito limitador são hipóteses. O pico calculado não especifica a peça física.',
    refs: ['XQ1', 'D10', 'R37', 'C2'],
  },
  boost: {
    nome: 'Elevador síncrono',
    arquivos: { elevador: '127 V · 250 kHz' },
    unidade: 'µs',
    grupo: [
      ['lxl2', 'Corrente em XL2', 'A', 3],
      ['no-sw', 'Nó de comutação', 'V', 2],
    ],
    texto:
      'A corrente no indutor aumenta com a chave baixa ligada. Na outra parte do período, XL2 entrega energia à saída de 54 V.',
    nota: 'A frequência de 250 kHz e XL2 de 120 µH foram escolhidos para o ensaio. O valor real do bloco marcado 121 precisa de confirmação.',
    refs: ['XL2', 'PQ16', 'PQ17', 'PU1'],
  },
  tempo: {
    nome: 'Tempo morto',
    arquivos: { pausa: 'Passo de 1 ns' },
    unidade: 'ns',
    grupo: [
      ['lo', 'Comando inferior', '', 2],
      ['hi', 'Comando superior', '', 2],
    ],
    texto:
      'Uma pausa separa o desligamento da chave inferior e a entrada da superior. No modelo, os comandos permanecem inativos juntos por cerca de 40 ns.',
    nota: 'Sinais normalizados entre 0 e 1. A duração foi definida para a simulação. A placa fotografada não foi medida.',
    refs: ['PU1', 'PQ16', 'PQ17'],
  },
};
class Oscilo {
  constructor(c) {
    this.c = c;
    const apontar = (e) => {
      if (!this.e || (e.pointerType === 'touch' && !e.buttons)) return;
      const x = e.clientX - this.c.getBoundingClientRect().left;
      const t = this.ini + lim((x - this.l) / (this.r - this.l), 0, 1) * (this.fim - this.ini);
      let a = 0,
        b = this.tempo.length - 1;
      while (a + 1 < b) {
        let m = (a + b) >> 1;
        if (this.tempo[m] <= t) a = m;
        else b = m;
      }
      this.cursor = Math.abs(this.tempo[a] - t) < Math.abs(this.tempo[b] - t) ? a : b;
      this.pedir();
    };
    c.addEventListener('pointermove', apontar);
    c.addEventListener('pointerdown', (e) => {
      c.setPointerCapture(e.pointerId);
      apontar(e);
    });
  }
  configurar() {
    this.e = experiencias[u.exp];
    this.arquivo = D.ensaios[u.ensaio];
    const a = this.arquivo;
    const escala = { ms: 1e3, µs: 1e6, ns: 1e9 }[this.e.unidade];
    this.tempo = a.apos_abertura_us || a.tempo_s.map((t) => (t - a.tempo_s[0]) * escala);
    this.ini = this.tempo[0];
    this.fim = this.tempo.at(-1);
    this.cursor = this.e.inicio
      ? this.tempo.findIndex((t) => t >= this.e.inicio)
      : Math.floor(this.tempo.length * 0.43);
    this.vals = this.e.grupo.map(([campo, nome, un, dec]) => {
      const v = a[campo],
        min = Math.min(...v),
        max = Math.max(...v);
      return { v, min, max, campo, nome, un, dec };
    });
    this.dimensionar();
  }
  mover(d) {
    this.cursor = lim(this.cursor + d, 0, this.tempo.length - 1);
    this.pedir();
  }
  dimensionar() {
    if (this.c.hidden) return;
    Object.assign(this, tamanhoCanvas(this.c));
    this.pedir();
  }
  pedir() {
    if (!this.raf)
      this.raf = requestAnimationFrame(() => {
        this.raf = 0;
        this.render();
      });
  }
  render() {
    if (this.c.hidden || !this.ctx || !this.e) return;
    const g = this.ctx,
      w = this.w,
      h = this.h,
      compacto = w < 650 || h < 500,
      letra = compacto ? 10 : 12;
    const l = (this.l = compacto ? 55 : 82),
      r = (this.r = w - (compacto ? 19 : 40));
    const topo = h < 540 ? 55 : 96,
      base = h < 540 ? 66 : 103;
    const q = (h - topo - base) / this.vals.length;
    const X = (x) => l + ((r - l) * (x - this.ini)) / (this.fim - this.ini);
    const marca = X(this.tempo[this.cursor]);
    const texto = (t, x, y, cor, al = 'left', n = letra, sans = false) => {
      g.font = sans ? `720 ${n}px Manrope,Arial` : `500 ${n}px Plex,monospace`;
      g.fillStyle = cor;
      g.textAlign = al;
      g.textBaseline = 'middle';
      g.fillText(t, x, y);
    };
    const linha = (x, y, x1, y1, c, a = 1) => {
      g.strokeStyle = c;
      g.lineWidth = a;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x1, y1);
      g.stroke();
    };
    const te = `${num(this.tempo[this.cursor], this.e.unidade === 'ns' ? 0 : 3)} ${this.e.unidade}`;
    g.clearRect(0, 0, w, h);
    this.vals.forEach(({ v, min, max, nome, un, dec }, idx) => {
      const cor = ['#71f2d4', '#ffd273'][idx];
      const start = topo + q * idx + (compacto ? 22 : 35),
        fim = topo + q * (idx + 1) - (compacto ? 21 : 38);
      const amp = max - min || 1;
      const Y = (z) => fim - (fim - start) * (0.084 + (0.832 * (z - min)) / amp);
      const txt = `${num(v[this.cursor], dec)} ${un}`;
      texto(nome, l, start - (compacto ? 12 : 20), cor, 'left', compacto ? 11 : 16, true);
      texto(txt, r, start - (compacto ? 12 : 20), '#fff', 'right', compacto ? 12 : 17);
      g.fillStyle = '#04131d85';
      g.fillRect(l, start, r - l, fim - start);
      const grade = compacto ? 4 : 6;
      for (let i = 0; i <= grade; i++) {
        const t = this.ini + ((this.fim - this.ini) * i) / grade;
        linha(X(t), start, X(t), fim, '#37516388');
        if (idx === this.vals.length - 1)
          texto(num(t, this.fim - this.ini > 100 ? 0 : 2), X(t), fim + 15, '#a6becc', 'center');
      }
      const gy = fim - start > 109 ? 4 : 2;
      for (let i = 0; i <= gy; i++) {
        const z = min + ((max - min) * i) / gy,
          y = Y(z);
        linha(l, y, r, y, '#45607185');
        texto(num(z, amp > 40 ? 0 : amp > 4 ? 1 : amp > 0.3 ? 2 : 3), l - 9, y, '#b6ccd8', 'right');
      }
      if (u.exp === 'carga') {
        g.setLineDash([5, 5]);
        linha(X(1.5), start, X(1.5), fim, '#ef9986');
        g.setLineDash([]);
        if (idx === 0 && !compacto) texto('Carga', X(1.5) + 6, start + 13, '#ffa893');
      }
      g.strokeStyle = cor;
      g.lineWidth = compacto ? 1.65 : 2.05;
      g.lineJoin = 'round';
      g.beginPath();
      v.forEach((y, i) => (i ? g.lineTo(X(this.tempo[i]), Y(y)) : g.moveTo(X(this.tempo[i]), Y(y))));
      g.stroke();
      linha(marca, start, marca, fim, '#f4fdffd0');
      g.fillStyle = cor;
      g.strokeStyle = '#0b1b26';
      g.lineWidth = 1.7;
      g.beginPath();
      g.arc(marca, Y(v[this.cursor]), 4.7, 0, 2 * Math.PI);
      g.fill();
      g.stroke();
      let sel = $('leitura' + idx);
      if (sel) sel.textContent = txt;
    });
    if ($('tempo')) $('tempo').textContent = te;
    if ($('amostra')) $('amostra').value = this.cursor;
  }
}
