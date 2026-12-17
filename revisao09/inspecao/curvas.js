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
  filtro: {
    nome: 'Filtro · dois X2',
    arquivos: { filtro5e80: '5 e 80 µH · 50 Ω', filtro50: 'Ordem · 50 Ω', filtro2: 'Ordem · 2 e 500 Ω' },
    unidade: 'kHz',
    comum: true,
    grupo: [
      ['A_dB', '5 µH', 'dB', 2],
      ['B_dB', '80 µH', 'dB', 2],
    ],
    outros: {
      filtro50: [
        ['A_dB', '330 nF primeiro', 'dB', 3],
        ['B_dB', '100 nF primeiro', 'dB', 3],
      ],
      filtro2: [
        ['A_dB', '330 nF primeiro', 'dB', 2],
        ['B_dB', '100 nF primeiro', 'dB', 2],
      ],
    },
    texto:
      'Perda de inserção entre os dois lados de XL1. No primeiro ensaio muda a indutância diferencial. Nos outros, invertemos os dois capacitores e mantemos 20 µH.',
    nota: 'Eixo logarítmico. Valores positivos indicam atenuação. Com 50 Ω nos dois lados, a troca de posição quase não aparece. A entrada de 2 Ω com saída de 500 Ω evidencia a diferença. Sem modelo de modo comum ou ensaio de conformidade.',
    refs: ['C23', 'XL1', 'XC5', 'R72', 'R73'],
    inicio: 65,
  },
  xq1: {
    nome: 'XQ1 · efeito da curva',
    arquivos: { xq127: '127 V · 3,34 µH', xq230: '230 V · 3,34 µH', xq25: '127 V · 25 µH' },
    unidade: 'µs',
    comum: true,
    grupo: [
      ['filme_V', 'Dreno · filme', 'V', 2],
      ['detalhe_V', 'Dreno · HCI70R600?', 'V', 2],
    ],
    texto:
      'A micrografia M14 sugere o HCI70R600. Compare a chave equivalente do filme com outra de 0,52 Ω cuja carga de saída varia com a tensão segundo a figura 5 da ficha.',
    nota: 'Alinhamento pelo desligamento anterior ao maior pico de cada caso. O circuito de proteção e a leitura da peça são hipóteses. O modelo não inclui avalanche. Nenhuma dessas curvas estabelece margem de operação.',
    refs: ['XQ1', 'C2', 'D10', 'R37', 'R38', 'T1'],
  },
  optica: {
    nome: 'U7 · onde medir?',
    arquivos: { opto: 'R42 · 10,70 kΩ', optob: 'R42 · 11,06 kΩ' },
    unidade: 'ms',
    comum: true,
    grupo: [
      ['antes_V', 'Amostra antes de L7', 'V', 3],
      ['depois_V', 'Amostra após L7', 'V', 3],
    ],
    texto:
      'A saída de 22 V é calculada por período. R42, R39 e R46 recebem o fio branco no primeiro circuito e a saída após L7 no segundo. Troque o divisor e compare.',
    nota: 'Modelo TL431 da TI. Trocar a resistência superior altera qual circuito fica mais próximo de 22 V. Não é possível resolver essa ligação conhecendo apenas a tensão nominal.',
    refs: ['U7', 'U8', 'L7', 'R41', 'R42'],
    inicio: 6.5,
  },
  ref: {
    nome: 'U7 · pulsos em REF',
    arquivos: { pino_REF: 'R42 · 10,70 kΩ' },
    unidade: 'µs',
    grupo: [
      ['antes_V', 'REF · antes de L7', 'V', 4],
      ['depois_V', 'REF · após L7', 'V', 4],
    ],
    texto:
      'Antes de L7, a referência recebe os pulsos produzidos pelo retificador. Depois, a ondulação diminui. Compare a amplitude indicada no eixo vertical de cada curva.',
    nota: 'Escalas verticais independentes para mostrar a ondulação de ambos os casos. Mesma malha de teste com modelos simplificados de U4 e U8.',
    refs: ['U7', 'U8', 'R42', 'R39', 'R46', 'L7'],
  },
  lm: {
    nome: 'PU1 · modelo da TI',
    arquivos: { carga_TI: 'Degrau de carga' },
    unidade: 'ms',
    comum: true,
    grupo: [
      ['filme_V', 'Controle matemático', 'V', 3],
      ['detalhe_V', 'LM5121 da TI', 'V', 3],
    ],
    texto:
      'O mínimo das duas saídas de 54 V é quase igual. Siga a curva até 3,15 ms. A tensão na simulação com LM5121 ultrapassa 54 V durante a recuperação.',
    nota: 'A primeira curva inclui o flyback. A segunda usa 22 V fixos. As duas começam com capacitores carregados e usam os mesmos componentes de potência do elevador.',
    refs: ['PU1', 'XL2', 'PQ16', 'PQ17', 'XJ2'],
  },
  partida: {
    nome: 'PU1 · rampa',
    arquivos: { rampa_TI: 'Capacitores descarregados' },
    unidade: 'ms',
    grupo: [
      ['saida_V', 'Saída de 54 V', 'V', 2],
      ['SS_V', 'Partida suave · SS', 'V', 3],
    ],
    texto:
      'O elevador parte com a saída descarregada e uma carga de 180 Ω. O ensaio produz um pico de 62,27 V. A simulação termina enquanto a tensão ainda está variando.',
    nota: 'Modelo LM5121 da TI. A alimentação de 22 V é ideal. VCC e bootstrap já estão carregados. Valor de SS e compensação propostos. O pico não foi medido na placa.',
    refs: ['PU1', 'XSM9', 'PC64', 'PC5', 'XJ2'],
  },
  drivers: {
    nome: 'PU1 · portas em volts',
    arquivos: { portas_TI: 'Doze microssegundos' },
    unidade: 'µs',
    comum: true,
    grupo: [
      ['LO_V', 'Porta de PQ17', 'V', 3],
      ['HO_SW_V', 'Porta de PQ16', 'V', 3],
    ],
    texto:
      'Tensões de comando simuladas pelo LM5121 da TI. Cada curva usa como referência o terminal fonte da respectiva chave. O sinal da chave de cima é HO menos SW.',
    nota: 'A leitura usa tensões em volts. A frequência simulada é de aproximadamente 247 kHz. Os valores de carga de porta e dos resistores de acionamento são estimativas.',
    refs: ['PU1', 'PQ17', 'PQ16', 'PR32'],
    inicio: 2.422,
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
        if (this.eixo[m] <= t) a = m;
        else b = m;
      }
      this.cursor = Math.abs(this.eixo[a] - t) < Math.abs(this.eixo[b] - t) ? a : b;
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
    this.freq = !!a.frequencia_Hz;
    this.tempo = this.freq
      ? a.frequencia_Hz.map((f) => f * 0.001)
      : a.apos_abertura_us || a.tempo_s.map((t) => (t - a.tempo_s[0]) * escala);
    this.eixo = this.freq ? this.tempo.map(Math.log10) : this.tempo;
    this.ini = this.eixo[0];
    this.fim = this.eixo.at(-1);
    this.cursor = this.e.inicio
      ? this.tempo.findIndex((t) => t >= this.e.inicio)
      : Math.floor(this.tempo.length * 0.43);
    this.vals = (this.e.outros?.[u.ensaio] || this.e.grupo).map(([campo, nome, un, dec]) => {
      const v = a[campo],
        min = Math.min(...v),
        max = Math.max(...v);
      return { v, min, max, campo, nome, un, dec };
    });
    if (u.exp === 'xq1' || u.exp === 'lm' || u.exp === 'partida') {
      const serie = this.vals[u.exp === 'partida' ? 0 : 1];
      this.cursor = serie.v.indexOf(u.exp === 'lm' ? serie.min : serie.max);
    }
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
    const marca = X(this.eixo[this.cursor]);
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
    const te = `${num(this.tempo[this.cursor], this.e.unidade === 'ns' ? 0 : this.freq && this.tempo[this.cursor] >= 1000 ? 1 : 3)} ${this.e.unidade}`;
    g.clearRect(0, 0, w, h);
    this.vals.forEach(({ v, min, max, nome, un, dec }, idx) => {
      if (this.e.comum) {
        min = Math.min(...this.vals.map((z) => z.min));
        max = Math.max(...this.vals.map((z) => z.max));
      }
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
      const grade = this.freq ? (compacto ? 3 : 6) : compacto ? 4 : 6;
      for (let i = 0; i <= grade; i++) {
        const t = this.ini + ((this.fim - this.ini) * i) / grade;
        linha(X(t), start, X(t), fim, '#37516388');
        if (idx === this.vals.length - 1)
          texto(
            this.freq ? num(10 ** t, Math.max(0, -Math.round(t))) : num(t, this.fim - this.ini > 100 ? 0 : 2),
            X(t),
            fim + 15,
            '#a6becc',
            i === grade && compacto ? 'right' : 'center',
          );
      }
      const gy = fim - start > 109 ? 4 : 2;
      for (let i = 0; i <= gy; i++) {
        const z = min + ((max - min) * i) / gy,
          y = Y(z);
        linha(l, y, r, y, '#45607185');
        texto(
          num(z, amp > 40 ? 0 : amp > 4 ? 1 : amp > 0.3 ? 2 : amp > 0.005 ? 3 : 4),
          l - 9,
          y,
          '#b6ccd8',
          'right',
        );
      }
      if (['carga', 'lm'].includes(u.exp)) {
        g.setLineDash([5, 5]);
        linha(X(1.5), start, X(1.5), fim, '#ef9986');
        g.setLineDash([]);
        if (idx === 0 && !compacto) texto('Carga', X(1.5) + 6, start + 13, '#ffa893');
      }
      g.strokeStyle = cor;
      g.lineWidth = compacto ? 1.65 : 2.05;
      g.lineJoin = 'round';
      g.beginPath();
      v.forEach((y, i) => (i ? g.lineTo(X(this.eixo[i]), Y(y)) : g.moveTo(X(this.eixo[i]), Y(y))));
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
