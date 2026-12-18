"""Rasterização do CAD, modelos didáticos e nuvem medida, em EGL."""

import sys
from functools import lru_cache
from pathlib import Path

import moderngl as gl
from texto import ANIMA, ROOT

sys.path.insert(0, str(ANIMA))
from motor import Filme3D, color, mat
from objetos import EXTRAS, geometria

PONTOS = """#version 430
uniform mat4 camera;
uniform float u;
uniform float escala;
in vec3 pos;
in vec4 cor;
out vec3 col;
void main(){
    float k=clamp((u+.65-(pos.x+54.)/108.)*1.53,0.,1.);
    float d=(1.-k)*(1.-k);
    vec3 p=pos+vec3(-14.*d,7.*d*sin(pos.x*1.3+pos.y),d*(33.+8.*sin(pos.y+pos.z*3.)));
    gl_Position=camera*vec4(p,1.);
    gl_PointSize=clamp(escala/gl_Position.w,1.,10.);
    col=pow(cor.rgb,vec3(.92))*1.04+vec3(.0,.011,.025);
    col=mix(col,vec3(.22,.90,1.),clamp(1.-k,0.,1.)*.77);
}"""
TINTA = """#version 430
in vec3 col;
out vec4 pixel;
void main(){
   vec2 d=gl_PointCoord-.5;
   if(dot(d,d)>.249)discard;
   pixel=vec4(col,1.);
}"""


@lru_cache(20)
def tint(x):
    return tuple(color(x) ** 0.45)


class Estudio(Filme3D):
    def __init__(self, w=2560, aa=4, *, altura=None):
        super().__init__(
            w,
            altura or w * 9 // 16,
            aa,
            3072 if w > 1600 else 1536,
            geometria=geometria,
            fundo=Path(__file__).with_name("estudio.frag"),
        )
        self.original = self.group(
            " ".join({k for k, t, m in self.info} - set(EXTRAS.split()))
        )
        self.base[self.group(EXTRAS), 4, 0] = 0
        self.pts = None
        self.reset()

    def reset(self):
        super().reset()
        self.nuvem = None
        self.scan = -2.0
        self.tom = "3cc9dc"
        self.lum = 1.115
        self.grid = 0.68
        self.vign = 0.52
        return self

    def compor(self, t):
        self.post["tom"].value = tint(self.tom)
        self.post["scan"].value = float(self.scan)
        self.post["nuvem"].value = float(self.nuvem is not None)
        return super().compor(t)

    def render(self, t=0):
        if self.nuvem is None:
            return super().render(t)
        c = self.ctx
        if self.pts is None:
            with (ROOT / "revisao10/3d/Frente_UDR.ply").open("rb") as src:
                line = src.readline()
                while line and line.strip() != b"end_header":
                    line = src.readline()
                buf = src.read()
            assert len(buf) == 1241911 * 16
            self.puntos = c.buffer(buf)
            self.bola = c.program(vertex_shader=PONTOS, fragment_shader=TINTA)
            self.pts = c.vertex_array(
                self.bola, [(self.puntos, "3f 4f1", "pos", "cor")]
            )
        self.geo.use()
        self.geo.clear(0, 0, 0, 0, depth=1)
        c.enable_only(gl.DEPTH_TEST | gl.PROGRAM_POINT_SIZE)
        mat(self.bola, "camera", self.M)
        self.bola["escala"].value = self.w * 0.16 * self.persp[2] / self.persp[3]
        self.bola["u"].value = float(self.nuvem)
        self.pts.render(gl.POINTS)
        if self.samples:
            c.copy_framebuffer(self.single, self.geo)
        return self.compor(t)
