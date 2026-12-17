"""Empacota a inspeção offline com a malha, o mapa de evidências e dados simulados."""

import base64
import csv
import hashlib
import io
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageOps

PASTA = Path(__file__).resolve().parent
REV = PASTA.parent
ROOT = REV.parent
LIB = ROOT / "visualizador/vendor"
DADOS = REV / "dados"
FOTOS = ROOT / "fotos/originais"
DEST = REV / "3d/Inspecao_UDR.html"
CACHE = ROOT / ".local/r09/inspecao"
CACHE.mkdir(exist_ok=True, parents=True)


def b64(b):
    return base64.b64encode(b).decode("ascii")


def dados(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("</", "<\\/")


def miniatura(p, tamanho=1920, qualidade=85, giro=0):
    """Descarta metadados. O original permanece intacto."""
    h = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    a = CACHE / f"{h}_{tamanho}_{qualidade}_{giro}.webp"
    if not a.exists():
        with Image.open(p) as img:
            im = ImageOps.exif_transpose(img).convert("RGB")
        if giro:
            im = im.rotate(-giro, Image.Resampling.BICUBIC, expand=True, fillcolor="#091520")
        im.thumbnail((tamanho, tamanho), Image.Resampling.LANCZOS)
        im.save(a, quality=qualidade, method=5)
    return "data:image/webp;base64," + b64(a.read_bytes())


def amostras():
    src = REV / "simulacao/resultados"
    saida = {}
    for arq, campos in [
        ("ac127", "rede bus"),
        ("ac68", "rede bus"),
        ("ac42", "rede bus"),
        ("ac230", "rede bus"),
        ("degrau_nominal", "out22 out54"),
        ("degrau_rede230", "out22 out54"),
        ("fly_nominal", "dreno ret-sw lmag gate"),
        ("fly_rede230", "dreno ret-sw lmag gate"),
        ("elevador", "lo hi lxl2 no-sw"),
        ("pausa", "lo hi no-sw"),
        ("pico_nominal", "apos_abertura_us dreno"),
        ("pico_limite", "apos_abertura_us dreno"),
    ]:
        with (src / (arq + ".csv")).open(encoding="utf-8-sig") as ar:
            registros = list(csv.DictReader(ar, delimiter=";"))
        saida[arq] = {
            k: [float(f"{float(d[k]):.10g}") for d in registros] for k in ["tempo_s", *campos.split()]
        }
    return saida


def acervo():
    with (ROOT / "fotos/microscopia.csv").open(encoding="utf-8-sig") as f:
        micros = list(csv.DictReader(f, delimiter=";"))
    fotos = {
        str(i): miniatura(FOTOS / f"{i:02d}.jpg", 2240 if i in [1, 5, 7, 8, 16, 18] else 1770)
        for i in range(1, 24)
    }
    for m in micros:
        fotos[m["id"]] = miniatura(FOTOS / "Dino-lite" / m["arquivo"], 1850, 88, int(m["giro_graus"]))
    return fotos, {m["id"]: m["referencias"] + " · " + m["marcacao"] for m in micros}


def verso():
    # Foto 07 retificada. O verso é mostrado virando a placa em torno do eixo X.
    with (DADOS / "registro.csv").open() as f:
        dados7 = next(d for d in csv.DictReader(f, delimiter=";") if d["foto"] == "7")
    p = 28
    h = np.float64(json.loads(dados7["H_pixel_para_mm"]))
    matriz = np.array([[p, 0, 0], [0, -p, p * 75], [0, 0, 1]]) @ h
    orig = cv.imread(str(FOTOS / "07.jpg"))
    aligned = cv.warpPerspective(orig, matriz, (100 * p, 75 * p), flags=cv.INTER_CUBIC)
    temp = io.BytesIO()
    Image.fromarray(cv.cvtColor(aligned, cv.COLOR_BGR2RGB)).save(temp, format="WEBP", quality=92)
    return "data:image/webp;base64," + b64(temp.getvalue())


def principal():
    cena = (REV / "3d/UDR_09.glb").read_bytes()
    cad = json.loads((DADOS / "montagem.json").read_text())
    rota = json.loads((DADOS / "roteamento.json").read_text())
    fotos, micro = acervo()
    assert len(fotos) == 33 and len(cad["parts"]) == 119
    assert all((set(p["photos"]) <= set(fotos)) for p in cad["parts"].values())
    assert len(rota["tracks"]) == 572
    icones = json.loads((LIB / "icons.json").read_text())
    with (DADOS / "terminais.csv").open() as f:
        pontos = list(csv.DictReader(f, delimiter=";"))
    reservas = {
        k: miniatura(REV / "3d" / (k + ".png"), 1450, 85)
        for k in ["frente", "verso", "explodida", "transformador"]
    }
    pacote = dict(
        cad=cad,
        rota=rota,
        ensaios=amostras(),
        fotos=fotos,
        micro=micro,
        verso=verso(),
        pontos=pontos,
        imagens=reservas,
        icones=icones,
    )
    licencas = "\n\n".join(a.read_text() for a in sorted(LIB.glob("LICENSE-*.txt")))
    template = (PASTA / "index.html").read_text()
    dados_js = "const D=" + dados(pacote) + ";\nconst GLB='" + b64(cena) + "';"
    js = "\n\n".join((PASTA / f).read_text() for f in ["modelo.js", "mapa.js", "curvas.js", "app.js"])
    fontes = (PASTA / "estilo.css").read_text()
    for nome in ("manrope", "plex"):
        fontes = fontes.replace("@@" + nome + "@@", b64((LIB / (nome + ".woff2")).read_bytes()))
    pagina = (
        template.replace("@@estilo@@", fontes)
        .replace("@@licencas@@", licencas.replace("-->", "--&gt;"))
        .replace("@@three@@", (LIB / "three160.min.js").read_text())
        .replace("@@dados@@", dados_js)
        .replace("@@app@@", js)
    )
    assert "@@app@@" not in pagina and pagina.count("</script>") == 3
    DEST.write_text(pagina, encoding="utf8")
    print(DEST.name, round(DEST.stat().st_size / 1e6, 2), "MB • CAD", hashlib.sha256(cena).hexdigest()[:12])


if __name__ == "__main__":
    principal()
