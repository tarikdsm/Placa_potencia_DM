"""Renderização do mesmo conjunto CAD com instâncias móveis por grupo e materiais físicos."""

import json
import sys
import time
from functools import lru_cache
from math import cos, radians, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from scipy.spatial.transform import Rotation

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "modelo"))
from malhas import MAT, PADS, PECAS, TEMP, unit

WORK = TEMP / "filme"
WORK.mkdir(parents=True, exist_ok=True)
T1 = (-29.85, -0.75, 8.3)
AQUA = "5aefdb"
ORANGE = "ffab5a"
GOLD = "ffdc63"
RED = "ff775f"
BLUE = "68aeff"
PINK = "e89caf"
INK = "081422"


def xyz(r, z=None):
    if isinstance(r, (tuple, list, np.ndarray)):
        return np.array(r, dtype="f4")
    if "." in r:
        p = PADS[r]
        return np.array((p["x"] - 50, 37.5 - p["y"], -1.74 if z is None else z), dtype="f4")
    p = PECAS[r]
    return np.array(
        (p["x"] - 50, 37.5 - p["y"], (p["z"] if p["face"] == "F" else -1.6 - p["z"]) if z is None else z),
        dtype="f4",
    )


def mix(a, b, f):
    return a + (b - a) * f


def clamp(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    u = clamp(x)
    return u * u * (3.0 - 2.0 * u)


def rot(a=(0, 0, 0)):
    return Rotation.from_euler("xyz", a, degrees=True).as_matrix()


@lru_cache(128)
def color(c):
    x = np.float32(list(bytes.fromhex(c))) / 255
    return np.where(x < 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def floats(a):
    return np.ascontiguousarray(a, dtype="f4").tobytes()


def mat(p, k, m):
    p[k].write(floats(m.T))


def camera(target, span, az, el, x=0.5, y=0.5, roll=0, lens=57, aspect=16 / 9):
    """Largura de quadro no plano de referência, azimute e elevação em graus."""
    a, e = map(radians, [az, el])
    t = xyz(target)
    d = span * lens / 36.0
    v = np.float64([sin(a) * cos(e), -cos(a) * cos(e), sin(e)])
    eye = t + d * v
    rt = np.array([cos(a), sin(a), 0])
    up = np.cross(v, rt)
    m = np.vstack([rt, up, v])
    if roll:
        m = rot((0, 0, roll)) @ m
    view = np.eye(4)
    view[:3, :3] = m
    view[:3, 3] = -m @ eye
    near = max(0.55, d * 0.12)
    far = d + 270.0
    proj = np.array(
        [
            [2 * d / span, 0, 1 - 2 * x, 0],
            [0, 2 * d * aspect / span, 2 * y - 1, 0],
            [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    return proj @ view, eye, (near, far, d, span), m


def light(back=False):
    eye = unit(np.array([-0.50, -0.60, 0.80] if not back else [-0.44, 0.48, -0.92]))
    rt = unit(np.cross([0, 0, 1], eye))
    up = np.cross(eye, rt)
    m = np.eye(4)
    m[:3, :3] = np.vstack([rt / 98, up / 98, -eye / 160])
    return m, eye


S_VERTEX = """#version 430
uniform mat4 luz;
uniform sampler2D dados;
in vec3 p;
in float id;
void main(){
    int k=int(id);
    vec4 op=texelFetch(dados,ivec2(4,k),0);
    if(op.x<.5 || op.z<.1){
        gl_Position=vec4(2,2,2,1);return;
    }
    vec4 r0=texelFetch(dados,ivec2(0,k),0);
    vec4 r1=texelFetch(dados,ivec2(1,k),0);
    vec4 r2=texelFetch(dados,ivec2(2,k),0);
    vec4 u=vec4(p,1.);
    gl_Position=luz*vec4(dot(r0,u),dot(r1,u),dot(r2,u),1.);
}"""
Q_VERTEX = """#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""


def tempos(v, g):
    # A seção helicoidal de cada fio é desenhada na ordem de enrolamento da malha.
    arr = np.zeros(len(v), "f4")
    if g in ["N1", "N2", "N3", "N4"]:
        turns = {"N1": 16, "N2": 4, "N3": 15, "N4": 3}[g]
        count = turns * 52 + 1
        n = 10 * count + 20
        for j in range(1 if g == "N4" else 2):
            a = j * len(v) // 2
            arr[a : a + n - 20] = np.repeat(np.linspace(0.01, 0.94, count), 10)
            arr[a + n - 20 : a + n - 10] = 0
            arr[a + n - 10 : a + n] = 0.94
            m = (len(v) if g == "N4" else len(v) // 2) - n
            arr[a + n : a + n + m // 2] = 2.0
            arr[a + n + m // 2 : a + n + m] = 2.955
    elif g == "folha":
        arr[:480] = np.tile(np.linspace(0, 1, 120), 4)
    elif g in ["T1_WHITE", "T1_BLACK", "T1_YELLOW"]:
        arr[:-28] = np.repeat(np.linspace(0, 1, 56), 14)
        arr[-14:] = 1.0
    return arr


def pack():
    src = np.load(TEMP / "malhas.npz")
    groups = json.loads((TEMP / "grupos.json").read_text())
    idx = 0
    vv = []
    ff = []
    for i, (r, g, m) in enumerate(groups):
        v = src[f"v{i}"]
        f = src[f"f{i}"]
        n = src[f"n{i}"]
        col, metal, rough = MAT[m]
        mat = np.broadcast_to([i, *color(col), metal, rough], (len(v), 6))
        vv.append(np.column_stack([v, n, mat, tempos(v, g)]))
        ff.append(f + idx)
        idx += len(v)
    return groups, np.vstack(vv).astype("f4"), np.vstack(ff).astype("u4")


class Filme3D:
    def __init__(self, w=1920, h=1080, samples=4, size=2304, *, geometria=pack, fundo=None):
        self.w = w
        self.h = h
        self.samples = samples
        self.ctx = c = gl.create_standalone_context(require=430, backend="egl")
        self.info, vs, fs = geometria()
        print(c.info["GL_RENDERER"], len(vs), "vértices", len(fs), "faces", flush=True)
        self.vbo = c.buffer(vs.tobytes())
        self.ibo = c.buffer(fs.tobytes())
        self.base = np.zeros((len(self.info), 5, 4), "f4")
        self.base[:, :3, :3] = np.eye(3)
        self.base[:, 4, :] = 1.0
        self.params = self.base.copy()
        self.last = None
        self.shadow_size = size
        self.ids = {}
        for i, (ref, tag, matl) in enumerate(self.info):
            for name in (ref, ":" + matl, ref + "/" + tag, "/" + tag):
                self.ids.setdefault(name, []).append(i)
        self.ids = {k: np.array(v) for k, v in self.ids.items()}
        self.params_tex = c.texture((5, len(self.info)), 4, dtype="f4")
        self.params_tex.filter = gl.NEAREST, gl.NEAREST
        self.prog = p = c.program(
            vertex_shader=(BASE / "objeto.vert").read_text(),
            fragment_shader=(BASE / "objeto.frag").read_text(),
        )
        p["dados"] = 0
        p["mapa"] = 1
        self.obj = c.vertex_array(
            p, [(self.vbo, "3f 3f 1f 4f 2f", "p", "n", "id", "base", "params")], self.ibo
        )
        self.sh = c.program(vertex_shader=S_VERTEX, fragment_shader="#version 430\nvoid main(){}")
        self.sh["dados"] = 0
        self.shadow = c.vertex_array(self.sh, [(self.vbo, "3f 12x 1f 24x", "p", "id")], self.ibo)
        self.map = c.depth_texture((size, size))
        self.map.repeat_x = self.map.repeat_y = False
        self.map.compare_func = "<="
        self.map.filter = gl.LINEAR, gl.LINEAR
        self.shadow_fbo = c.framebuffer(depth_attachment=self.map)
        self.albedo = c.texture((w, h), 4, dtype="f1")
        self.albedo.repeat_x = self.albedo.repeat_y = False
        self.depth = c.depth_texture((w, h))
        self.depth.compare_func = ""
        self.depth.repeat_x = self.depth.repeat_y = False
        self.depth.filter = gl.NEAREST, gl.NEAREST
        self.single = c.framebuffer([self.albedo], self.depth)
        self.geo = (
            self.single
            if not samples
            else c.framebuffer(
                [c.renderbuffer((w, h), 4, samples=samples)], c.depth_renderbuffer((w, h), samples=samples)
            )
        )
        self.post = c.program(vertex_shader=Q_VERTEX, fragment_shader=(fundo or BASE / "fundo.frag").read_text())
        self.post["placa"] = 2
        self.post["distancia"] = 3
        self.post["tela"] = (float(w), float(h))
        self.screen = c.vertex_array(self.post, [])
        self.final = c.framebuffer([c.renderbuffer((w, h), 4, dtype="f1")])
        self.pic = np.empty((h, w, 4), dtype="u1")
        self.reset()

    def reset(self):
        self.params[:] = self.base
        self.cam((0, 0, 4), 158, -20, 52)
        self.lum = 1.0
        self.backbright = 1.0
        self.grid = 0.78
        self.vign = 0.58
        self.focus = (0.0, 0.0)
        self.solo = False
        self.show = True
        return self

    def cam(self, target, span, az=0, el=60, x=0.5, y=0.5, roll=0, lens=57, dof=0, bias=0):
        self.M, self.eye, self.persp, self.basis = camera(
            target, span, az, el, x, y, roll, lens, self.w / self.h
        )
        self.center = (x, y, span)
        self.focus = (bias, dof)
        self.back = el < 0
        return self

    def proj(self, pts):
        p = np.asarray(pts)
        q = p @ self.M[:, :3].T + self.M[:, 3]
        return (q[..., :2] / q[..., 3, None] * [0.5, -0.5] + 0.5) * [1920, 1080]

    def point(self, ref, z=None):
        p = xyz(ref, z)
        key = ref if isinstance(ref, str) else ""
        if key in self.ids:
            m = self.params[self.ids[key][0], :3]
            p = m[:, :3] @ p + m[:, 3]
        return self.proj(p)

    @lru_cache(600)
    def group(self, k):
        if isinstance(k, str):
            k = k.split()
        return (
            np.unique(np.concatenate([self.ids[n] for n in k if n in self.ids]))
            if any(n in self.ids for n in k)
            else np.array([], dtype=int)
        )

    def move(self, id, delta=(0.0, 0.0, 0.0), angles=(0.0, 0.0, 0.0), pivot=(0, 0, 0), size=1.0):
        idx = self.group(id)
        R = rot(angles) * size
        piv = xyz(pivot)
        m = self.params[idx, :3, :]
        m = R @ m
        m[:, :, 3] += piv - R @ piv + delta
        self.params[idx, :3, :] = m
        return self

    def hide(self, k):
        self.params[self.group(k), 4, 0] = 0.0

    def only(self, k):
        self.params[:, 4, 0] = 0.0
        self.params[self.group(k), 4, 0] = 1.0
        return self

    def glow(self, k, tint=AQUA, strength=0.87, dim=None):
        ids = self.group(k)
        if dim is not None:
            self.params[:, 4, 1] = dim
        self.params[ids, 4, 1] = 1.0
        self.params[ids, 3, :3] = color(tint)
        self.params[ids, 3, 3] = strength
        return self

    def grow(self, id, t):
        idx = self.group(id)
        self.params[idx, 4, 2] = t
        self.params[idx, 4, 0] = float(t > 0.0)

    def bobinas(self):
        self.params[self.group("T1/N1 T1/N2 T1/N3 T1/N4"), 4, 3] = 0.0

    def opened(self, t):
        if t <= 0.001:
            return
        # Separação conforme a posição global de cada componente.
        for k, a in PECAS.items():
            if k not in self.ids:
                continue
            idx = self.ids[k]
            y = 37.5 - a["y"]
            x = a["x"] - 50
            dz = (14.0 + a["z"] * 0.6) if a["face"] == "F" else -15.0
            self.params[idx, :3, 3] += np.float32([x * 0.24, y * 0.29, dz]) * t
        self.params[self.ids["Fixacao"], 2, 3] += 6 * t

    def render(self, t=0):
        c = self.ctx
        p = self.prog
        lm, L = light(self.back)
        if self.show:
            self.params_tex.write(self.params.tobytes())
            self.params_tex.use(0)
            c.enable_only(gl.DEPTH_TEST)
            # O mapa de sombras independe da posição da câmera.
            now = (self.back, self.params[:, :3].tobytes(), self.params[:, 4, 0].tobytes())
            if self.last != now:
                self.last = now
                self.shadow_fbo.use()
                self.shadow_fbo.clear(depth=1.0)
                mat(self.sh, "luz", lm)
                self.shadow.render(gl.TRIANGLES)
            self.geo.use()
            self.geo.clear(0, 0, 0, 0, depth=1.0)
            mat(p, "camera", self.M)
            mat(p, "luz", lm)
            p["olho"].value = tuple(self.eye)
            p["solar"].value = tuple(L)
            p["verso"] = float(self.back)
            p["luzMix"] = float(self.lum)
            self.map.use(1)
            self.obj.render(gl.TRIANGLES)
            if self.samples:
                c.copy_framebuffer(self.single, self.geo)
        else:
            self.single.use()
            self.single.clear(0, 0, 0, 0, depth=1.0)
        return self.compor(t)

    def compor(self, t):
        """Aplica o fundo e lê o quadro, inclusive para fontes de geometria adicionais."""
        c = self.ctx
        c.enable_only(0)
        self.final.use()
        self.albedo.use(2)
        self.depth.use(3)
        pp = self.post
        pp["perspectiva"] = self.persp
        pp["posicao"] = self.center
        pp["estilo"] = (t, self.grid, self.backbright, self.vign)
        pp["foco"] = self.focus
        self.screen.render(gl.TRIANGLES, vertices=3)
        self.final.read_into(self.pic, components=4, alignment=1)
        return self.pic


if __name__ == "__main__":
    from PIL import Image

    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1280
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    g = Filme3D(w, w * 9 // 16, s)
    for i in range(24):
        g.reset()
        if i == 0:
            g.cam((5, 1, 6), 180, -17, 46, 0.51, 0.48)
        elif i == 1:
            g.cam((1, 3, -1), 162, -8, -65, 0.51, 0.45)
        elif i == 2:
            g.cam(T1, 59, -22, 58, 0.43, 0.47, dof=0.3)
        elif i == 3:
            g.only("T1/N1 T1/N2 T1/N3 T1/N4 T1/carretel").cam(T1, 47, 30, 17, 0.59, 0.45)
            g.move("T1/N4", (0, 0, 7))
        elif i == 4:
            g.cam("PU1", 31, -12, -62, 0.58, 0.5, dof=0.8).glow("PU1", AQUA, 0.59, 0.36)
        else:
            if i == 5:
                start = time.perf_counter()
            g.cam((0, 0, 5), 160, -20 + i * 0.4, 52)
        img = g.render(i / 24)
        if i < 5:
            Image.fromarray(img).save(WORK / f"gpu{i}.png")
    print(f"{(time.perf_counter() - start) / 19 * 1000:.2f} ms/quadro")
