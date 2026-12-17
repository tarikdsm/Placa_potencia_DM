/* Inspeção 2D do modelo proposto sobre a foto ou as duas faces de cobre. */
function tamanhoCanvas(c) {
  const s = Math.min(devicePixelRatio || 1, 2);
  const w = c.clientWidth,
    h = c.clientHeight;
  if (!w || !h) return;
  c.width = Math.round(w * s);
  c.height = Math.round(h * s);
  const ctx = c.getContext('2d');
  ctx.setTransform(s, 0, 0, s, 0, 0);
  return { w, h, ctx };
}
class Tracado {
  constructor(c) {
    this.c = c;
    this.x = 50;
    this.y = 37.5;
    this.zoom = 1;
    this.carregarImagem(u.tomada);
    this.ilhas = Object.values(pecas).flatMap((v) =>
      (v.aba ? [v.aba, ...v.pads] : v.pads).map((z) => ({
        ...z,
        ref: v.ref,
        face: v.face,
        key: v.ref + '.' + z.num,
      })),
    );
    gestos(c, {
      mover: (dx, dy) => {
        this.x -= dx / this.s;
        this.y -= dy / this.s;
        this.pedir();
      },
      zoom: (f, x, y) => this.mudarZoom(f, x, y),
      apontar: (x, y, e) => {
        if (e.pointerType === 'touch') return;
        const p = this.proximo(x, y);
        this.c.style.cursor = p ? 'pointer' : 'grab';
        let label = p
          ? `<b>${p.key}</b>${p.spot ? p.spot + ' · ' : ''}${p.net || 'Em aberto'} · ${D.cad.grades[p.grade]}`
          : '';
        tooltip(label, x, y);
      },
      selecionar: (x, y) => {
        const p = this.proximo(x, y);
        if (p) selecionarPino(p.key, true);
        else {
          const t = this.trilha(x, y);
          if (t) selecionarRede(t);
        }
      },
    });
  }
  carregarImagem(n) {
    if (n === this.numero) return;
    this.numero = n;
    this.foto = new Image();
    this.foto.onload = () => this.pedir();
    this.foto.src = D.alinhadas[n].imagem;
  }
  pedir() {
    if (!this.raf)
      this.raf = requestAnimationFrame(() => {
        this.raf = 0;
        this.render();
      });
  }
  dimensionar() {
    if (this.c.hidden) return;
    Object.assign(this, tamanhoCanvas(this.c));
    this.pedir();
  }
  padrao() {
    this.x = 50;
    this.y = 37.5;
    this.zoom = 1;
    this.pedir();
  }
  sy(y) {
    return u.face === 'B' ? 75 - y : y;
  }
  mudarZoom(k, x = this.w / 2, y = this.h / 2) {
    if (!this.s) return;
    const z = this.zoom;
    this.zoom = lim(z * k, 0.75, 28);
    this.x += ((x - this.w / 2) / this.s) * (1 - z / this.zoom);
    this.y += ((y - this.h / 2) / this.s) * (1 - z / this.zoom);
    this.pedir();
  }
  focar(ref) {
    const p = pecas[ref];
    const c = u.pino && pinInfo(u.pino);
    this.x = c ? c.x : p.x;
    this.y = this.sy(c ? c.y : p.y);
    this.zoom = lim(67 / Math.max(p.w, p.h), 2, 10);
    this.pedir();
  }
  visivel(p) {
    return p.drill || p.face === u.face;
  }
  proximo(x, y) {
    if (u.traco === 'original') return null;
    const px = this.x + (x - this.w / 2) / this.s,
      py = this.sy(this.y + (y - this.h / 2) / this.s);
    let min = Infinity,
      resp = null;
    for (const p of this.ilhas) {
      if (!this.visivel(p)) continue;
      const d = Math.hypot(p.x - px, p.y - py);
      if (d < Math.max((p.w + p.h) * 0.33, 8 / this.s) && d < min) {
        min = d;
        resp = p;
      }
    }
    return resp;
  }
  trilha(x, y) {
    if (u.traco === 'original') return null;
    const px = this.x + (x - this.w / 2) / this.s,
      py = this.sy(this.y + (y - this.h / 2) / this.s);
    let min = Infinity,
      resp = null;
    for (const [face, net, w, [x1, y1], [x2, y2], grade] of D.rota.tracks) {
      if (face !== u.face || (u.traco === 'foto' && grade !== 'foto') || u.traco === 'nada') continue;
      const dx = x2 - x1,
        dy = y2 - y1;
      const t = lim(((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy), 0, 1);
      const d = Math.hypot(x1 + dx * t - px, y1 + dy * t - py);
      if (d < Math.max(w * 0.6, 4.6 / this.s) && d < min) {
        min = d;
        resp = net;
      }
    }
    return resp;
  }
  render() {
    if (this.c.hidden || !this.ctx || !this.w) return;
    const g = this.ctx,
      h = this.h,
      w = this.w,
      verso = u.face === 'B',
      soFoto = verso && u.traco === 'original',
      comFoto = verso && (u.foto > 0.01 || soFoto);
    const margem = h < 550 ? 104 : 161;
    const s = (this.s = Math.min((w - 24) / 100, (h - margem) / 75) * this.zoom);
    if (s <= 0) return;
    this.x = lim(this.x, (-w * 0.3) / s, 100 + (w * 0.3) / s);
    this.y = lim(this.y, (-h * 0.25) / s, 75 + (h * 0.25) / s);
    const X = (v) => w * 0.5 + (v - this.x) * s,
      Y = (v) => h * 0.5 + (this.sy(v) - this.y) * s;
    const fatores = { foto: '#ffce62', manual: '#73edcf', busca: '#89baff' };
    const path = (pts) => {
      g.beginPath();
      pts.forEach(([x, y], i) => {
        if (i) g.lineTo(X(x), Y(y));
        else g.moveTo(X(x), Y(y));
      });
    };
    const dot = (x, y, r, c, esp = 0) => {
      g.beginPath();
      g.arc(X(x), Y(y), r, 0, Math.PI * 2);
      if (esp) {
        g.strokeStyle = c;
        g.lineWidth = esp;
        g.stroke();
      } else {
        g.fillStyle = c;
        g.fill();
      }
    };
    const textos = [];
    const nota = (x, y, t, c = '#edfbff', n = 11, r = 0) => {
      const px = X(x),
        py = Y(y);
      if (px < 3 || px > w - 3 || py < 24 || py > h - 24) return;
      g.font = `500 ${n}px Plex, monospace`;
      const largo = g.measureText(t).width + 10;
      const q = { x: px, y: py - r, a: largo, b: n + 6 };
      if (
        textos.some(
          (z) => Math.abs(z.x - q.x) < (z.a + q.a) / 2 + 2 && Math.abs(z.y - q.y) < (z.b + q.b) / 2 + 1,
        )
      )
        return;
      textos.push(q);
      g.fillStyle = '#0a1721e0';
      g.beginPath();
      g.roundRect(q.x - largo / 2, q.y - q.b / 2, largo, q.b, 4);
      g.fill();
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillStyle = c;
      g.fillText(t, q.x, q.y);
    };
    g.clearRect(0, 0, w, h);
    g.save();
    path(D.cad.outline);
    g.closePath();
    g.lineWidth = 2;
    g.strokeStyle = '#7db0a0';
    g.stroke();
    g.fillStyle = '#0d302f';
    g.fill();
    g.clip();
    this.carregarImagem(u.tomada);
    const mm = [0.2, 0.5, 1, 2, 5, 10, 20, 50].filter((i) => i * s < 108).pop() || 0.1;
    $('escala').innerHTML = `<span style="width:${s * mm}px"></span>≈ ${num(mm)} mm`;
    if (comFoto && this.foto.complete && this.foto.naturalWidth) {
      const {
        caixa: [x, y, dx, dy],
        borda,
      } = D.alinhadas[u.tomada];
      g.save();
      path(borda);
      g.closePath();
      g.clip();
      g.globalAlpha = soFoto ? 1 : u.foto;
      g.drawImage(this.foto, X(x), Y(y), dx * s, dy * s);
      if (u.tomada !== '7') {
        g.globalAlpha = 0.82;
        g.strokeStyle = '#d4ebee';
        g.lineWidth = 2;
        g.setLineDash([7, 7]);
        g.stroke();
      }
      g.restore();
      if (this.zoom > 2 && !contemFoto(u.tomada, this.x, this.sy(this.y))) {
        $('escala').textContent = 'Centro fora da ' + fotoId(u.tomada).toLowerCase();
      }
    }
    if (soFoto) {
      g.restore();
      return;
    }
    const destaque = !!(u.rede || u.abertos || u.pino || u.marca);
    if (u.traco === 'tudo' && u.zonas) {
      for (const [face, net, poly] of D.rota.planes) {
        if (face !== u.face) continue;
        path(poly);
        g.closePath();
        g.fillStyle = net === u.rede ? '#52ffcc45' : '#a6d6bb19';
        g.fill();
        g.strokeStyle = net === u.rede ? '#a4ffe7' : '#82bca878';
        g.lineWidth = 1;
        g.stroke();
      }
    }
    g.lineCap = 'round';
    g.lineJoin = 'round';
    if (u.traco !== 'nada') {
      for (let atual of [false, true])
        for (const [face, net, esp, a, b, grau] of D.rota.tracks) {
          if (face !== u.face || atual !== (net === u.rede) || (u.traco === 'foto' && grau !== 'foto'))
            continue;
          g.globalAlpha = atual ? 0.99 : destaque ? 0.22 : comFoto ? 0.78 : 0.87;
          const wid = Math.max(1.2, esp * s);
          path([a, b]);
          if (atual) {
            g.strokeStyle = '#060f1ab0';
            g.lineWidth = wid + 4;
            g.stroke();
          }
          g.lineWidth = wid;
          g.strokeStyle = fatores[grau];
          if (grau === 'busca') g.setLineDash([Math.max(0.34 * s, 1.7), Math.max(0.23 * s, 1.45)]);
          else if (grau === 'manual') g.setLineDash([Math.max(0.67 * s, 3.8), Math.max(0.26 * s, 1.8)]);
          g.stroke();
          g.setLineDash([]);
        }
      g.globalAlpha = 1;
      if (u.traco === 'tudo')
        for (const [x, y, net, d, drill] of D.rota.vias) {
          dot(x, y, Math.max(1.75, s * d * 0.5), net === u.rede ? '#ffffbd' : '#90a9c0');
          dot(x, y, Math.max(0.9, s * drill * 0.5), '#112c36');
        }
    }
    if (u.traco !== 'nada' || u.abertos) {
      for (const [x, y, d] of D.cad.holes) {
        dot(x, y, d * s * 0.5, '#0c1d28');
        dot(x, y, d * s * 0.5, '#c6b08a', 1.2);
      }
    }
    const foco = [];
    for (const p of this.ilhas) {
      if (!this.visivel(p)) continue;
      const especial = u.pino === p.key,
        sel =
          especial ||
          (p.ref === u.ref && !u.pino && !u.rede) ||
          (p.net && u.rede === p.net) ||
          (u.abertos && p.grade === '-');
      if (u.traco === 'nada' && !sel) continue;
      if (sel && !p.termica) foco.push(p);
      const col = especial ? '#ffe97d' : p.grade === '-' ? '#ff9270' : sel ? '#59ffe3' : '#dcebe6';
      g.globalAlpha = sel ? 1 : destaque ? 0.32 : comFoto ? 0.66 : 0.89;
      g.save();
      g.translate(X(p.x), Y(p.y));
      g.rotate(((verso ? -1 : 1) * p.rot * Math.PI) / 180);
      g.fillStyle = col;
      if (p.termica) {
        // Abaixo do DFN há uma superfície comum aos contatos de dreno.
        g.fillStyle = sel ? '#67efdd66' : '#dcebe639';
        g.strokeStyle = col;
        g.lineWidth = 1.5;
        g.setLineDash([4, 3]);
        g.beginPath();
        g.roundRect(-p.w * s * 0.5, -p.h * s * 0.5, p.w * s, p.h * s, 0.12 * Math.min(p.w, p.h) * s);
        g.fill();
        g.stroke();
      } else if (p.drill) {
        if (['S19', 'S28', 'S29'].includes(p.spot))
          g.fillRect(-p.w * s * 0.5, -p.h * s * 0.5, p.w * s, p.h * s);
        else {
          g.beginPath();
          g.arc(0, 0, p.w * s * 0.5, 0, Math.PI * 2);
          g.fill();
        }
        g.fillStyle = '#132a33';
        g.beginPath();
        g.arc(0, 0, p.drill * s * 0.5, 0, Math.PI * 2);
        g.fill();
      } else {
        g.beginPath();
        g.roundRect(-p.w * s * 0.5, -p.h * s * 0.5, p.w * s, p.h * s, 0.12 * Math.min(p.w, p.h) * s);
        g.fill();
      }
      g.restore();
      g.globalAlpha = 1;
      if (sel && !p.termica) {
        const r = Math.max(5, Math.max(p.w, p.h) * s * 0.5 + 3);
        dot(p.x, p.y, r, '#04131e', 4);
        dot(p.x, p.y, r, col, 2);
      }
    }
    g.restore();
    if (u.marca && verso) {
      const x = +borda.x,
        y = +borda.y;
      dot(x, y, 1.4 * s + 4, '#ffce61', 2.5);
      nota(x, y, 'S34', '#ffda68', 12, 1.4 * s + 20);
    }
    foco.sort((a, b) => (a.key === u.pino ? -1 : b.key === u.pino ? 1 : 0));
    for (const p of foco)
      nota(
        p.x,
        p.y,
        p.key + (p.spot ? ' ' + p.spot : ''),
        p.key === u.pino ? '#ffe999' : p.grade === '-' ? '#ffac96' : '#76ffdc',
        11,
        Math.max(17, Math.max(p.w, p.h) * s * 0.5 + 14),
      );
    if (u.rotulos && !destaque) {
      const lista = Object.values(pecas)
        .filter((p) => p.face === u.face)
        .sort((a, b) => b.w * b.h - a.w * a.h);
      for (const p of lista) {
        if (p.ref === u.ref || (p.w * s < 17 && p.h * s < 17)) continue;
        nota(p.x, p.y, p.ref, '#f5fbff', w > 680 ? 11 : 10);
      }
    }
  }
}
