"""Triangulação densa de pares. A posição e o tamanho dos componentes não entram no cálculo."""

from itertools import product

import cv2 as cv
import numpy as np
from numpy.linalg import norm
from vistas import poses as ler_poses

poses = ler_poses()
limites = np.array(list(product([0.0, 100.0], [0.0, 75.0], [-1.4, 28.0])))


def norm1(v):
    return v / norm(v)


def converter(k, ux, uy, mat, f, dx):
    _c, r, (l, a, b, kd), _w, _h = poses[k]
    tr = (r @ mat.T).astype("f4")
    x = (ux - dx) / f
    y = uy / f
    u = tr[0, 0] * x + tr[0, 1] * y + tr[0, 2]
    v = tr[1, 0] * x + tr[1, 1] * y + tr[1, 2]
    z = tr[2, 0] * x + tr[2, 1] * y + tr[2, 2]
    u /= z
    v /= z
    dist = l * (1 + kd * (u * u + v * v))
    return (u * dist + a - 0.5).astype("f4"), (v * dist + b - 0.5).astype("f4")


def reamostrar(pasta, key, sx, sy):
    img = cv.imread(str(pasta / key))
    h, w = img.shape[:2]
    im = cv.remap(img, sx, sy, cv.INTER_LINEAR)
    val = (sx > 2) & (sx < w - 3) & (sy > 2) & (sy < h - 3)
    return im, val


def geometria(a, b, f):
    """Alinha a linha epipolar com X e limita a disparidade pelos vértices do volume."""
    o = poses[a][0]
    o2 = poses[b][0]
    L = norm(o2 - o)
    e1 = (o2 - o) / L
    alvo = np.array([50.0, 37.5, 9.0])
    e2 = norm1(np.cross(e1, alvo - o))
    e3 = np.cross(e2, e1)
    tr = np.stack([e1, e2, e3])
    p = (limites - o) @ tr.T
    z = p[:, 2]
    if z.min() <= 0:
        raise ValueError(a, b, z)
    x, y = (p[:, :2] * f / z[:, None]).T
    dmin = np.floor(f * L / z.max()) - 6
    disp = int(np.ceil((f * L / z.min() - dmin + 5) / 16) * 16)
    u0 = int(np.floor(x.min())) - disp - 3
    v0 = int(np.floor(y.min())) - 5
    w = int(np.ceil(x.max())) + 4 - u0
    h = int(np.ceil(y.max())) + 4 - v0
    return tr, L, dmin, disp, u0, v0, w, h


def par(pasta, a, b, f=1640.0):
    tr, L, dmin, disp, u0, v0, w, h = geometria(a, b, f)
    if disp <= 0 or max(w, h) > 3800:
        raise ValueError("Retificação impossível.")
    xx = np.arange(u0, u0 + w, dtype="f4")[None, :]
    yy = np.arange(v0, v0 + h, dtype="f4")[:, None]
    left, mask = reamostrar(pasta, a, *converter(a, xx, yy, tr, f, 0))
    right, mask2 = reamostrar(pasta, b, *converter(b, xx, yy, tr, f, dmin))

    # No plano da direita, a origem é deslocada dmin para reduzir a busca.
    def cinza(img):
        g = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
        return cv.createCLAHE(clipLimit=2.0, tileGridSize=(14, 11)).apply(g)

    gl, gr = map(cinza, (left, right))

    def calc(g1, g2):
        st = cv.StereoSGBM_create(0, disp, 5, 8 * 25, 32 * 25, 1, 39, 9, 80, 2, cv.STEREO_SGBM_MODE_SGBM_3WAY)
        return st.compute(g1, g2).astype("f4") / 16

    dl = calc(gl, gr)
    band = np.ones((5, 5), "uint8")
    ml = cv.erode(mask.astype("uint8"), band)
    mr = cv.erode(mask2.astype("uint8"), band)
    u = xx - u0 - dl
    valid = (ml > 0) & (dl > 1) & (dl < disp - 2)
    ix = np.rint(np.maximum(u, 0)).astype("i4").clip(0, w - 1)
    iy = np.arange(h)[:, None]
    valid &= mr[iy, ix] > 0
    # A margem da direita também participa da correspondência inversa.
    pad = np.pad(gr, ((0, 0), (0, disp)), mode="edge")
    pbl = np.pad(gl, ((0, 0), (0, disp)), mode="edge")
    dr = calc(np.ascontiguousarray(pad[:, ::-1]), np.ascontiguousarray(pbl[:, ::-1]))[:, ::-1]
    valid &= np.abs(dr[iy, ix] - dl) < 1.15
    px, py = np.where(valid)[::-1]
    z = f * L / (dl[py, px] + dmin)
    xyz = np.column_stack([(px + u0) * z / f, (py + v0) * z / f, z]) @ tr + poses[a][0]
    ok = np.all((xyz > [-0.4, -0.4, -0.7]) & (xyz < [100.4, 75.4, 28]), axis=1)
    x, y = px[ok], py[ok]
    col = (left[y, x, ::-1].astype(float) + right[y, ix[y, x], ::-1]) * 0.5
    return xyz[ok].astype("f4"), np.rint(col).astype("u1")


def pares():
    """Somente vistas oblíquas do mesmo filme com base de 17,5 a 41,5 mm."""
    for t in ["v53", "v54"]:
        nomes = [k for k in poses if k.startswith(t)]
        for a in nomes:
            o = poses[a][0]
            for b in nomes:
                if b <= a:
                    continue
                L = norm(o - poses[b][0])
                if 17.5 < L < 41.5:
                    yield a, b
