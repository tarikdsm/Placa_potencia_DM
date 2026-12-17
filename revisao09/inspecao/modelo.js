/* Leitor do GLB exportado por modelo/exportar.py. Os vértices já estão em coordenadas globais. */
class Montagem {
  constructor(canvas) {
    this.c = canvas;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(31, 1, 0.5, 1800);
    this.dom = $('etiquetas');
    this.pick = new THREE.Raycaster();
    this.obj = [];
    this.center = new THREE.Vector3(0, 0, 7);
    this.ang = -0.29;
    this.polar = 0.79;
    this.desloc = new THREE.Vector2(0, 0);
    this.span = 130;
    this.abrir = 0;
    this.zoom = 1;
    this.semWebGL = false;
    try {
      const ctx = canvas.getContext('webgl2', {
        antialias: true,
        alpha: true,
        powerPreference: 'high-performance',
      });
      if (!ctx) {
        this.semWebGL = true;
        return;
      }
      this.r = new THREE.WebGLRenderer({ canvas, context: ctx, antialias: true, alpha: true });
      // Evita centenas de passagens de sombra na emulação por CPU.
      const ext = ctx.getExtension('WEBGL_debug_renderer_info');
      const cpu =
        ext && /swiftshader|llvmpipe|software rasterizer/i.test(ctx.getParameter(ext.UNMASKED_RENDERER_WEBGL));
      this.r.shadowMap.enabled = !cpu && window.innerWidth > 790;
      this.r.shadowMap.autoUpdate = false;
      this.r.shadowMap.type = THREE.PCFSoftShadowMap;
      this.r.outputColorSpace = THREE.SRGBColorSpace;
      this.r.toneMapping = THREE.ACESFilmicToneMapping;
      this.r.toneMappingExposure = 1.055;
      this.r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.85));
      this.luz();
      this.importar();
    } catch (ex) {
      this.semWebGL = true;
      console.warn('Usando vistas de referência. O mapa e os gráficos continuam disponíveis.', ex);
      return;
    }
    gestos(canvas, {
      mover: (dx, dy, op) => {
        this.anim = null;
        if (op) {
          this.pan(dx, dy);
        } else {
          this.ang += dx * 0.007;
          this.polar -= dy * 0.007;
        }
        this.pedir();
      },
      zoom: (q) => this.mudarZoom(q),
      apontar: (x, y, e) => {
        if (e.pointerType === 'touch') return;
        const m = this.toca(x, y);
        this.c.style.cursor = m ? 'pointer' : 'grab';
        tooltip(m ? `<b>${m.ref}</b> ${m.msg}` : '', x, y);
      },
      selecionar: (x, y) => {
        const ob = this.toca(x, y);
        if (!ob) return;
        if (u.modo === 't1') selecionarCamada(ob.grupo);
        else if (ob.fio) selecionarFio(ob.fio, false);
        else selecionarRef(ob.ref, false);
      },
    });
  }
  luz() {
    // Painéis de luz difusa para reflexos nos terminais e na máscara.
    const paleta = document.createElement('canvas');
    paleta.width = 512;
    paleta.height = 256;
    const ctx = paleta.getContext('2d'),
      grad = ctx.createLinearGradient(0, 0, 0, 256);
    for (const [p, c] of [
      [0, '#d8e7f2'],
      [0.34, '#8395aa'],
      [0.49, '#344759'],
      [0.67, '#a2a49d'],
      [1, '#acb7c9'],
    ])
      grad.addColorStop(p, c);
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 512, 256);
    for (let [x, y, w, h, c] of [
      [22, 36, 90, 70, '#fffaf5'],
      [152, 26, 185, 22, '#f2f8ff'],
      [427, 30, 28, 119, '#fafdff'],
      [268, 163, 130, 52, '#fffefa'],
      [94, 151, 25, 66, '#dffaff'],
    ]) {
      ctx.fillStyle = c;
      ctx.fillRect(x, y, w, h);
    }
    const env = new THREE.CanvasTexture(paleta);
    env.colorSpace = THREE.SRGBColorSpace;
    env.mapping = THREE.EquirectangularReflectionMapping;
    const pm = new THREE.PMREMGenerator(this.r);
    this.ilum = pm.fromEquirectangular(env);
    this.scene.environment = this.ilum.texture;
    pm.dispose();
    env.dispose();
    this.scene.add(new THREE.AmbientLight(0xd5e6fb, 0.19));
    for (let [x, y, z, color, power] of [
      [-54, -42, 125, 0xfff5df, 2.65],
      [40, 52, 93, 0xd9faff, 1.18],
      [-46, -70, -122, 0xf4faff, 2.55],
      [97, 45, -60, 0xc3e1ff, 0.94],
    ]) {
      const l = new THREE.DirectionalLight(color, power);
      l.position.set(x, y, z);
      if (this.r.shadowMap.enabled && Math.abs(z) > 120) {
        l.castShadow = true;
        const s = z > 0 ? 1536 : 1024;
        l.shadow.mapSize.set(s, s);
        Object.assign(l.shadow.camera, { near: 5, far: 260, left: -73, right: 73, bottom: -68, top: 68 });
        l.shadow.camera.updateProjectionMatrix();
        l.shadow.bias = -0.00013;
        l.shadow.normalBias = 0.065;
      }
      this.scene.add(l);
    }
  }
  importar() {
    const raw = atob(GLB),
      buf = new ArrayBuffer(raw.length),
      u8 = new Uint8Array(buf);
    for (let j = 0; j < raw.length; j++) u8[j] = raw.charCodeAt(j);
    const dv = new DataView(buf),
      n = dv.getUint32(12, true),
      bin = n + 28;
    const g = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n)));
    const accessors = {};
    const attr = (idx) => {
      if (accessors[idx]) return accessors[idx];
      const a = g.accessors[idx],
        v = g.bufferViews[a.bufferView];
      const offset = bin + (v.byteOffset || 0) + (a.byteOffset || 0);
      const size = a.type === 'VEC3' ? 3 : 1,
        ctor = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array }[a.componentType];
      return (accessors[idx] = new THREE.BufferAttribute(new ctor(buf, offset, size * a.count), size));
    };
    const mats = g.materials.map((m) => {
      const p = m.pbrMetallicRoughness;
      const color = new THREE.Color().fromArray(p.baseColorFactor);
      return new THREE.MeshStandardMaterial({
        name: m.name,
        color,
        roughness: p.roughnessFactor,
        metalness: p.metallicFactor,
        envMapIntensity: 0.86,
        side: THREE.DoubleSide,
      });
    });
    for (const m of g.meshes) {
      const def = m.primitives[0],
        { referencia: ref, grupo } = m.extras;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', attr(def.attributes.POSITION));
      geo.setAttribute('normal', attr(def.attributes.NORMAL));
      geo.setIndex(attr(def.indices));
      const mat = mats[def.material];
      const mesh = new THREE.Mesh(geo, mat);
      mesh.scale.setScalar(1000);
      mesh.rotation.x = Math.PI / 2;
      mesh.name = m.name;
      mesh.castShadow = ref !== 'PCI' || grupo === 'base';
      mesh.receiveShadow = true;
      const dono = ref === 'Terminais' ? grupo.replace(/^(ilha|solda)_/, '') : ref;
      const fio = ref === 'T1' ? Object.keys(fios).find((k) => fios[k].id === grupo) : null;
      mesh.userData = { ref, grupo, dono, mat, fio };
      this.obj.push(mesh);
      this.scene.add(mesh);
    }
  }
  material(mesh, color) {
    let d = mesh.userData;
    if (!color) {
      mesh.material = d.mat;
      return;
    }
    if (!d.lit) d.lit = d.mat.clone();
    d.lit.emissive.set(color);
    d.lit.emissiveIntensity = d.fio && u.fio ? 0.64 : 0.18;
    mesh.material = d.lit;
  }
  distribuir() {
    const t = u.modo === 't1',
      e = this.abrir;
    const dispo = [t, e, u.cabos].join(':');
    if (this.dispo !== dispo) {
      this.r.shadowMap.needsUpdate = true;
      this.dispo = dispo;
    }
    for (let ob of this.obj) {
      const { ref, grupo, dono, fio } = ob.userData;
      ob.visible = t ? ref === 'T1' : grupo !== 'chicote' || u.cabos;
      ob.position.set(0, 0, 0);
      if (!ob.visible) continue;
      let acento = null;
      if (t) {
        // O corte separa as seções para leitura. A distância expandida não é uma cota física.
        const pos = {
          base: -14,
          ferrite_inferior: -13,
          carretel: -8,
          N1: -4,
          N2: 8,
          N3: 21,
          N4: 32,
          folha: 44,
          isolamento: 49,
          ferrite_superior: 54,
          faixa: 65,
        };
        if (fio && e > 0.16) ob.visible = false;
        if (grupo === 'isolamento' && e > 0.15) ob.visible = false;
        ob.position.z = (pos[grupo] || 0) * e;
        if (u.camada === grupo) acento = camadas[grupo]?.cor || '#6cebd0';
      } else {
        if (pecas[ref]) ob.position.z = (pecas[ref].face === 'F' ? 1 : -0.67) * 25 * e;
        if (ref === 'Fixacao' && e > 0.01) ob.visible = false;
        if (u.ref === dono && !u.fio) acento = '#4fe4c4';
        if (fio && u.fio === fio) acento = fios[fio].luz;
      }
      this.material(ob, acento);
    }
  }
  dimensionar() {
    if (this.semWebGL) return;
    this.w = this.c.clientWidth;
    this.h = this.c.clientHeight;
    if (!this.w || !this.h) return;
    this.r.setSize(this.w, this.h, false);
    this.cam.aspect = this.w / this.h;
    this.cam.updateProjectionMatrix();
    this.pedir();
  }
  padrao(view = u.vista, animar = true) {
    if (this.semWebGL) {
      this.c.hidden = true;
      $('reserva').hidden = false;
      $('reserva').src =
        D.imagens[
          u.modo === 't1' ? 'transformador' : view === 'B' ? 'verso' : view === 'exp' ? 'explodida' : 'frente'
        ];
      $('etiquetas').replaceChildren();
      return;
    }
    let pos = { ang: -0.34, polar: 0.76, x: 0, y: 0, z: 7, span: 130, abrir: 0 };
    if (u.modo === 't1') {
      let k = u.abertura;
      pos = { ang: -0.49, polar: 1.25, x: -29.85, y: -0.75, z: 8.5 + 25 * k, span: 60 + 54 * k, abrir: k };
    } else if (view === 'F') pos = { ...pos, ang: 0, polar: 0, span: 116, z: 5 };
    else if (view === 'B') pos = { ...pos, ang: 0, polar: Math.PI, span: 116, z: 0 };
    else if (view === 'exp') pos = { ...pos, ang: -0.51, polar: 1.12, span: 154, abrir: 1 };
    if (view === 'zoom' && u.modo === 'placa' && u.ref) {
      const p = pecas[u.ref],
        fr = p.face === 'F';
      pos = {
        ...pos,
        x: p.x - 50,
        y: 37.5 - p.y,
        z: fr ? p.z * 0.59 : -1.6 - p.z * 0.5,
        span: Math.max(13, Math.max(p.w, p.h, p.z) * 2.2),
        ang: fr ? -0.19 : 0,
        polar: fr ? 0.45 : Math.PI,
      };
    }
    if (u.fio && u.modo === 'placa' && view === 'fio') {
      const amarelo = u.fio === 'C';
      pos = { ...pos, x: -25, y: amarelo ? -11 : 11, z: 8, span: 60, polar: 0.87, ang: amarelo ? 0.56 : -2.72 };
    }
    this.ligar(pos, animar);
  }
  ligar(dest, animar) {
    this.anim = null;
    const vals = {
      ang: this.ang,
      polar: this.polar,
      span: this.span,
      abrir: this.abrir,
      x: this.center.x,
      y: this.center.y,
      z: this.center.z,
      px: this.desloc.x,
      py: this.desloc.y,
      zoom: this.zoom,
    };
    const prox = (a, b) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a));
    dest.ang = prox(this.ang, dest.ang);
    dest.polar = prox(this.polar, dest.polar);
    dest.px = 0;
    dest.py = 0;
    dest.zoom = 1;
    const ajusta = (r) => {
      const m = (k) => vals[k] * (1 - r) + dest[k] * r;
      for (let k of ['ang', 'polar', 'span', 'abrir', 'zoom']) this[k] = m(k);
      this.center.set(m('x'), m('y'), m('z'));
      this.desloc.set(m('px'), m('py'));
    };
    if (!animar || reducao) ajusta(1);
    else this.anim = { t: performance.now(), ajusta };
    this.pedir();
  }
  pan(x, y) {
    this.desloc.x += x;
    this.desloc.y += y;
    this.pedir();
  }
  mudarZoom(k) {
    this.anim = null;
    this.zoom = lim(this.zoom * k, 0.36, 16);
    this.pedir();
  }
  render() {
    this.raf = 0;
    if (this.semWebGL || this.c.hidden || !this.w || !this.h) return;
    if (this.anim) {
      const r = lim((performance.now() - this.anim.t) / 520, 0, 1);
      this.anim.ajusta(r * r * (3 - 2 * r));
      if (r < 1) this.pedir();
      else this.anim = null;
    }
    this.distribuir();
    const { sin, cos } = Math;
    const a = this.ang,
      b = this.polar;
    const dir = new THREE.Vector3(sin(a) * sin(b), -cos(a) * sin(b), cos(b));
    this.cam.up.set(-sin(a) * cos(b), cos(a) * cos(b), sin(b));
    const right = new THREE.Vector3(cos(a), sin(a), 0);
    const h = this.h,
      w = this.w,
      ratio = w / h,
      pequeno = h < 540;
    const livre = lim((h - (pequeno ? 97 : 163)) / h, 0.51, 0.9);
    const t = u.modo === 't1';
    const alt = this.span * (t ? 1 : u.vista === 'exp' ? 0.86 : 0.735);
    const mundo = Math.max(alt / livre, this.span / ratio) / this.zoom;
    const dist = mundo / (2 * Math.tan((Math.PI * 31) / 360));
    const alvo = this.center
      .clone()
      .addScaledVector(right, (-this.desloc.x * mundo) / h)
      .addScaledVector(this.cam.up, (this.desloc.y * mundo) / h);
    this.cam.position.copy(alvo).addScaledVector(dir, dist);
    this.cam.lookAt(alvo);
    this.cam.updateMatrixWorld();
    this.r.render(this.scene, this.cam);
    this.legendas();
  }
  pedir() {
    if (!this.raf && !this.semWebGL) this.raf = requestAnimationFrame(() => this.render());
  }
  toca(x, y) {
    if (this.semWebGL) return;
    this.pick.setFromCamera(new THREE.Vector2((2 * x) / this.w - 1, 1 - (2 * y) / this.h), this.cam);
    const found = this.pick.intersectObjects(
      this.obj.filter((m) => m.visible),
      false,
    );
    for (const hit of found) {
      const { dono, grupo, fio, ref } = hit.object.userData;
      if (ref === 'PCI') return;
      if (!pecas[dono]) continue;
      if (u.modo === 't1' && !camadas[grupo]) continue;
      return {
        ref: dono,
        grupo,
        fio,
        msg: u.modo === 't1' ? camadas[grupo].nome : fio ? fios[fio].id : display(pecas[dono]),
      };
    }
  }
  legendas() {
    if (!u.rotulos) {
      this.dom.replaceChildren();
      return;
    }
    const w = this.w,
      h = this.h,
      fr = Math.cos(this.polar) > 0,
      t = u.modo === 't1',
      pequeno = w < 650 || h < 465;
    const pos = [],
      fiosAtivos = u.fio && fr;
    const testa = (k, vet, label, acao, sel = false, cor = '', extra = '') => {
      const pt = new THREE.Vector3(...vet).project(this.cam);
      let x = (pt.x + 1) * w * 0.5,
        y = (1 - pt.y) * h * 0.5;
      if (pt.z > 1 || pt.z < -1 || x < 1 || x > w - 1 || y < 36 || y > h - 37) return;
      const larg =
        (pequeno ? 18 : 31) +
        label.length * (pequeno ? 6.5 : 7.7) +
        (pequeno || !extra ? 0 : extra.length * 7.6 + 14);
      const dir = x < w * 0.5 ? -1 : 1;
      for (const [dx, dy] of [
        [dir, -0.55],
        [dir, 0.64],
        [-dir, -0.55],
        [-dir, 0.66],
        [0, -1],
        [0, 1],
        [dir, -1.12],
        [dir, 1.13],
      ]) {
        const nx = lim(
          x + dx * (larg * 0.6 + (t ? 35 : k === 'T1' && !pequeno ? 46 : 14)),
          larg * 0.5 + 10,
          w - larg * 0.5 - 10,
        );
        const ny = y + dy * (pequeno ? 33 : 48),
          m = pequeno ? 53 : 85;
        if (
          ny < m ||
          ny > h - m ||
          pos.some(
            (a) => Math.abs(a.nx - nx) < (larg + a.larg) * 0.5 + 7 && Math.abs(a.ny - ny) < (pequeno ? 28 : 37),
          )
        )
          continue;
        pos.push({ k, x, y, nx, ny, larg, label, acao, sel, cor, extra });
        return;
      }
    };
    if (t) {
      for (const k of [u.camada, ...Object.keys(camadas).filter((x) => x !== u.camada)]) {
        const a = camadas[k];
        if (!a || (this.abrir < 0.2 && k !== 'faixa')) continue;
        if (this.abrir < 0.45 && k !== u.camada) continue;
        const ob = this.obj.find((o) => o.userData.ref === 'T1' && o.userData.grupo === k);
        if (!ob || !ob.visible) continue;
        const box = new THREE.Box3().setFromObject(ob),
          v = box.getCenter(new THREE.Vector3());
        const sg = ['N1', 'N3', 'folha', 'faixa'].includes(k) ? -1 : 1;
        v.x += sg * (box.max.x - box.min.x) * 0.36;
        testa(k, v.toArray(), a.sigla, 'camada', u.camada === k, a.cor, a.curto);
      }
    } else if (fiosAtivos) {
      for (let k of [u.fio, ...Object.keys(fios).filter((i) => i !== u.fio)]) {
        const f = fios[k];
        testa(k, f.vetor, f.nome, 'fio', u.fio === k, f.luz, f.solda);
      }
    } else {
      let refs = fr
        ? ['T1', 'XC1', 'XL2', 'J1', 'XL1', 'XJ2', 'XQ1', 'J3']
        : ['U4', 'PU1', 'D6', 'U8', 'D10', 'R20', 'U9'];
      if (u.ref) refs = [u.ref, ...refs.filter((q) => q !== u.ref)];
      if (u.vista === 'zoom' && u.ref) refs = refs.filter((q) => q !== u.ref);
      for (const k of refs) {
        const p = pecas[k];
        if ((p.face === 'F') !== fr) continue;
        if (pequeno && pos.length >= 4) break;
        let z = fr ? p.z + 25 * this.abrir : -1.61 - p.z - 16.75 * this.abrir;
        testa(
          k,
          [p.x - 50, 37.5 - p.y, z],
          k,
          'ref',
          u.ref === k,
          k === 'T1' ? '#ffcd64' : '',
          k === u.ref || ['T1', 'J1', 'PU1', 'D6'].includes(k) ? apodos[k] || '' : '',
        );
      }
    }
    const cls = pos.map((a) => a.acao + a.k + a.sel).join('|');
    if (this.dom.dataset.cls !== cls || this.dom.childElementCount !== pos.length + 1) {
      this.dom.dataset.cls = cls;
      this.dom.innerHTML =
        `<svg width="100%" height="100%" aria-hidden="true"></svg>` +
        pos
          .map(
            (s) =>
              `<button data-${s.acao}="${s.k}" class="etiqueta ${s.sel ? 'on' : ''}" style="--d:${s.cor || '#76ebd4'}">${s.label}${s.extra ? '<em>' + esc(s.extra) + '</em>' : ''}</button>`,
          )
          .join('');
    }
    this.dom.firstChild.innerHTML = pos
      .map((s, i) => {
        this.dom.children[i + 1].style.left = s.nx + 'px';
        this.dom.children[i + 1].style.top = s.ny + 'px';
        let c = s.sel ? '#8ffde6' : s.cor || '#b8e3ef';
        return `<path d="M ${s.x} ${s.y} L ${s.nx} ${s.ny}" stroke="${c}" stroke-opacity=".86" stroke-width="1.15"/><circle cx="${s.x}" cy="${s.y}" r="3" fill="${c}" stroke="#142b37" stroke-width=".8"/>`;
      })
      .join('');
  }
}
