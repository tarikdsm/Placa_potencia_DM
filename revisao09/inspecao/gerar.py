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
        arquivo = FOTOS / "Dino-lite" / m["arquivo"]
        assert hashlib.sha256(arquivo.read_bytes()).hexdigest().upper() == m["sha256"], m["id"]
        fotos[m["id"]] = miniatura(arquivo, 1850, 88, int(m["giro_graus"]))
    return fotos, {m["id"]: m["referencias"] + " · " + m["marcacao"] for m in micros}


def alinhadas():
    """Recortes reais de cada tomada, em coordenadas do CAD. Não fundir fotos distintas."""
    with (DADOS / "registro.csv").open() as f:
        matrizes = list(csv.DictReader(f, delimiter=";"))
    contorno = np.float32([[0, 0], [100, 0], [100, 75], [0, 75]])
    dados = {}
    for r in matrizes:
        n = r["foto"]
        orig = cv.imread(str(FOTOS / f"{int(n):02d}.jpg"))
        h = np.float64(json.loads(r["H_pixel_para_mm"]))
        b, a = np.array(orig.shape[:2]) - 2
        cantos = np.float64([[1, 1], [a, 1], [a, b], [1, b]])
        proj = cv.perspectiveTransform(cantos[None], h)[0].astype(np.float32)
        area, inter = cv.intersectConvexConvex(contorno, proj)
        assert area > 40 and inter is not None, n
        borda = inter.reshape(-1, 2).astype("float64")
        x0, y0 = borda.min(axis=0)
        x1, y1 = borda.max(axis=0)
        # Cada recorte tem seus próprios limites. Os vazios ficam sem foto no navegador.
        densidade = np.sqrt(a * b / abs(cv.contourArea(proj)))
        ppm = min(50, max(10, round(densidade)), np.sqrt(6700000 / ((x1 - x0) * (y1 - y0))))
        w, hpx = np.ceil(np.array([x1 - x0, y1 - y0]) * ppm).astype(int)
        sx, sy = w / (x1 - x0), hpx / (y1 - y0)
        matriz = np.array([[sx, 0, -sx * x0], [0, -sy, sy * y1], [0, 0, 1]]) @ h
        foto = cv.warpPerspective(orig, matriz, (int(w), int(hpx)), flags=cv.INTER_CUBIC)
        ok, bloco = cv.imencode(".webp", foto, [cv.IMWRITE_WEBP_QUALITY, 91 if n in ("7", "8", "9") else 86])
        assert ok
        dados[n] = dict(
            imagem="data:image/webp;base64," + b64(bloco.tobytes()),
            caixa=[round(float(v), 5) for v in (x0, y1, x1 - x0, y1 - y0)],
            borda=borda.round(5).tolist(),
            pares=int(r["inliers"]),
            erro=float(r["erro_mediano_mm"]),
        )
    assert len(dados) == 13 and "7" in dados
    return dados


def principal():
    cena = (REV / "3d/UDR_09.glb").read_bytes()
    cad = json.loads((DADOS / "montagem.json").read_text())
    rota = json.loads((DADOS / "roteamento.json").read_text())
    fotos, micro = acervo()
    assert len(fotos) == 23 + len(micro) and len(cad["parts"]) == 119
    assert all((set(p["photos"]) <= set(fotos)) for p in cad["parts"].values())
    assert len(rota["tracks"]) == 584 and len(rota["vias"]) == 54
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
        alinhadas=alinhadas(),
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
