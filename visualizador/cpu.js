// Alternativa para sessões remotas sem WebGL. Usa a geometria e a câmera
// ortográfica do próprio mapa, inclusive nas vistas oblíquas e no verso.
function criarCPU(THREE, canvas) {
  'use strict';
  const ctx = canvas.getContext('2d', { alpha: true });
  const mv = new THREE.Matrix4(), mvp = new THREE.Matrix4(), nm = new THREE.Matrix3();
  const textures = new WeakMap();
  let width = 0, height = 0, frame, depth, px;
  // Posição, iluminação difusa, brilho, U e V. Reutiliza a memória entre peças.
  const step = 7;
  let v = new Float32Array(4096 * step);

  function setSize(w, h) {
    w = Math.max(1, Math.round(w));
    h = Math.max(1, Math.round(h));
    if (w === width && h === height) return;
    canvas.width = width = w;
    canvas.height = height = h;
    frame = ctx.createImageData(w, h);
    px = frame.data;
    depth = new Float32Array(w * h);
  }

  // Uma pirâmide por textura mantém letras pequenas legíveis ao afastar a câmera.
  function readTexture(map) {
    if (!map || !map.image?.width) return null;
    const saved = textures.get(map);
    if (saved && saved.version === map.version) return saved.levels;
    const levels = [];
    let src = map.image, w = src.width, h = src.height;
    try {
      while (w && h) {
        const tile = document.createElement('canvas');
        tile.width = w; tile.height = h;
        const g = tile.getContext('2d', { willReadFrequently: true });
        g.drawImage(src, 0, 0, w, h);
        levels.push(g.getImageData(0, 0, w, h));
        if (Math.min(w, h) < 8) break;
        src = tile;
        w >>= 1; h >>= 1;
      }
    } catch {
      // O navegador pode bloquear a leitura de texturas externas.
      textures.set(map, { version: map.version, levels: null });
      return null;
    }
    textures.set(map, { version: map.version, levels });
    return levels;
  }

  function project(geo, matrix, map) {
    const { position: pos, normal, uv } = geo.attributes;
    if (v.length < pos.count * step) v = new Float32Array(pos.count * step);
    const m = matrix.elements, n = nm.elements;
    if (map?.matrixAutoUpdate) map.updateMatrix();
    const t = map?.matrix.elements;
    for (let i = 0, k = 0; i < pos.count; ++i, k += step) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      v[k]   = (1 + m[0]*x + m[4]*y + m[8]*z + m[12]) * width * .5 - .5;
      v[k+1] = (1 - m[1]*x - m[5]*y - m[9]*z - m[13]) * height * .5 - .5;
      v[k+2] = m[2]*x + m[6]*y + m[10]*z + m[14];
      if (normal) {
        const a = normal.getX(i), b = normal.getY(i), c = normal.getZ(i);
        let nx = a*n[0]+b*n[3]+c*n[6], ny = a*n[1]+b*n[4]+c*n[7], nz = a*n[2]+b*n[5]+c*n[8];
        const norm = (nz < 0 ? -1 : 1) / (Math.sqrt(nx*nx + ny*ny + nz*nz) || 1);
        nx *= norm; ny *= norm; nz *= norm;
        const key = Math.max(0, -.44*nx + .54*ny + .715*nz);
        const fill = Math.max(0, .82*nx + .38*ny + .42*nz);
        v[k+3] = .56 + .46*key + .16*fill + .032*ny;
        let gloss = Math.max(0, -.238*nx + .292*ny + .926*nz);
        gloss *= gloss; gloss *= gloss; gloss *= gloss; gloss *= gloss;
        v[k+4] = gloss*gloss + .22*fill*fill*fill*fill;
      } else {
        v[k+3] = 1; v[k+4] = 0;
      }
      if (t && uv) {
        const u = uv.getX(i), vv = uv.getY(i);
        v[k+5] = u*t[0] + vv*t[3] + t[6];
        const texY = u*t[1] + vv*t[4] + t[7];
        v[k+6] = map.flipY ? 1-texY : texY;
      }
    }
  }

  function srgb(c) {
    return 255 * (c <= .0031308 ? 12.92*c : 1.055*Math.pow(c, 1/2.4) - .055);
  }

  function draw(geo, mat, start, end, mirror, ink) {
    const ids = geo.index?.array;
    const tex = geo.attributes.uv && readTexture(mat.map);
    if (!tex && ink) return;
    const basic = mat.isMeshBasicMaterial || ink;
    const spec = basic ? 0 : (10 + (mat.metalness || 0)*74) * (1.16 - .75*(mat.roughness ?? .5));
    const er = srgb((mat.emissive?.r || 0) * (mat.emissiveIntensity ?? 1));
    const eg = srgb((mat.emissive?.g || 0) * (mat.emissiveIntensity ?? 1));
    const eb = srgb((mat.emissive?.b || 0) * (mat.emissiveIntensity ?? 1));
    const cr = srgb(mat.color?.r ?? 1), cg = srgb(mat.color?.g ?? 1), cb = srgb(mat.color?.b ?? 1);
    const alpha = mat.transparent ? mat.opacity : 1;
    const bias = mat.polygonOffset ? mat.polygonOffsetUnits * 1e-7 : 0;
    const side = mat.side;
    for (let i = start; i + 2 < end; i += 3) {
      const a = (ids ? ids[i] : i) * step;
      const b = (ids ? ids[i+1] : i+1) * step;
      const c = (ids ? ids[i+2] : i+2) * step;
      const ax = v[a], ay = v[a+1], bx = v[b], by = v[b+1], cx = v[c], cy = v[c+1];
      const dx1 = bx-ax, dy1 = by-ay, dx2 = cx-ax, dy2 = cy-ay;
      const area = dx1*dy2 - dy1*dx2;
      if (Math.abs(area) < 1e-7) continue;
      const front = mirror ? area > 0 : area < 0;
      if (side !== THREE.DoubleSide && (side === THREE.FrontSide) !== front) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(ax,bx,cx)));
      const x1 = Math.min(width - 1, Math.floor(Math.max(ax,bx,cx)));
      const y0 = Math.max(0, Math.ceil(Math.min(ay,by,cy)));
      const y1 = Math.min(height - 1, Math.floor(Math.max(ay,by,cy)));
      if (x0 > x1 || y0 > y1) continue;
      const inv = 1/area, dbx = dy2*inv, dcx = -dy1*inv;
      const dby = -dx2*inv, dcy = dx1*inv;
      const za = v[a+2] + bias, dzb = v[b+2]-v[a+2], dzc = v[c+2]-v[a+2];
      let pixels, tw, th, ua, va, ub, vb, uc, vc;
      if (tex) {
        ua = v[a+5]; va = v[a+6];
        ub = v[b+5]-ua; vb = v[b+6]-va;
        uc = v[c+5]-ua; vc = v[c+6]-va;
        const density = Math.abs((ub*vc-uc*vb)*inv) * tex[0].width * tex[0].height;
        const level = Math.min(tex.length-1, Math.max(0, Math.floor(.5*Math.log2(density)+.25)));
        pixels = tex[level].data; tw = tex[level].width; th = tex[level].height;
      }
      for (let y = y0; y <= y1; ++y) {
        let wb = dbx*(x0-ax) + dby*(y-ay), wc = dcx*(x0-ax) + dcy*(y-ay);
        let j = y*width+x0;
        for (let x = x0; x <= x1; ++x, ++j, wb += dbx, wc += dcx) {
          if (wb < -1e-7 || wc < -1e-7 || wb+wc > 1.0000001) continue;
          const z = za + wb*dzb + wc*dzc;
          if (z < -1 || z > 1 || (mat.depthTest && z > depth[j] + 1e-7)) continue;
          const wa = 1-wb-wc;
          const lit = basic ? 1 : wa*v[a+3] + wb*v[b+3] + wc*v[c+3];
          const shine = spec * (wa*v[a+4] + wb*v[b+4] + wc*v[c+4]);
          let r = cr*lit, g = cg*lit, bl = cb*lit, opacity = alpha;
          if (tex) {
            const tx = Math.max(0,Math.min(tw-1, Math.floor(tw*(ua+wb*ub+wc*uc))));
            const ty = Math.max(0,Math.min(th-1, Math.floor(th*(va+wb*vb+wc*vc))));
            const k = 4*(ty*tw + tx);
            opacity *= pixels[k+3]/255;
            if (opacity < mat.alphaTest || opacity <= 0) continue;
            r *= pixels[k]/255; g *= pixels[k+1]/255; bl *= pixels[k+2]/255;
          }
          if (mat.depthWrite) depth[j] = z;
          if (!mat.colorWrite) continue;
          r += er + shine; g += eg + shine; bl += eb + shine*1.06;
          const k = j*4;
          if (opacity < 1) {
            const old = (1-opacity) * px[k+3]/255, total = old+opacity;
            px[k]   = (r*opacity + px[k]*old)/total;
            px[k+1] = (g*opacity + px[k+1]*old)/total;
            px[k+2] = (bl*opacity + px[k+2]*old)/total;
            px[k+3] = total*255;
          } else {
            px[k] = r; px[k+1] = g; px[k+2] = bl; px[k+3] = 255;
          }
        }
      }
    }
  }

  function render(scene, camera) {
    if (!frame) setSize(canvas.width, canvas.height);
    scene.updateMatrixWorld();
    camera.updateMatrixWorld();
    depth.fill(Infinity);
    px.fill(0);
    const queue = [];
    scene.traverseVisible(obj => {
      if (!obj.isMesh || !camera.layers.test(obj.layers)) return;
      const geo = obj.geometry;
      if (!geo.attributes.position) return;
      const opts = geo.drawRange;
      const end = Math.min(opts.start + opts.count, geo.index?.count ?? geo.attributes.position.count);
      const add = (mat, lo, hi) => {
        if (!mat?.visible || mat.opacity <= 0 || lo >= hi) return;
        const tint = !!obj.userData.tinta;
        queue.push({ obj, mat, lo, hi, tint, pass: mat.transparent || tint || !mat.depthWrite ? 1 : 0 });
      };
      if (Array.isArray(obj.material)) {
        for (const g of geo.groups) add(obj.material[g.materialIndex], Math.max(g.start, opts.start), Math.min(g.start+g.count, end));
      } else add(obj.material, opts.start, end);
    });
    queue.sort((a,b) => a.pass-b.pass || a.obj.renderOrder-b.obj.renderOrder);
    for (const { obj, mat, lo, hi, tint } of queue) {
      mv.multiplyMatrices(camera.matrixWorldInverse, obj.matrixWorld);
      mvp.multiplyMatrices(camera.projectionMatrix, mv);
      nm.getNormalMatrix(mv);
      project(obj.geometry, mvp, mat.map);
      draw(obj.geometry, mat, lo, hi, mv.determinant() < 0, tint);
    }
    ctx.putImageData(frame, 0, 0);
  }

  return { setSize, render };
}
