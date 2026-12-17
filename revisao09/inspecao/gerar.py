"""Empacota a inspeção offline com a malha, o mapa de evidências e dados simulados."""

import base64
import csv
import hashlib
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
    ti = src.parent / "fabricante/resultados"
    micro = src.parent / "microscopia/resultados"

    def ler_csv(base, nome):
        return np.genfromtxt(base / (nome + ".csv"), names=True, delimiter=";")

    def incluir(nome, **series):
        tamanho = len(next(iter(series.values())))
        if tamanho < 2 or any(len(v) != tamanho or not np.isfinite(v).all() for v in series.values()):
            raise ValueError(f"Curva incompleta em {nome}")
        saida[nome] = {k: v.tolist() for k, v in series.items()}

    def comparar(nome, relogio, x, y, t, z):
        # Eixo comum de todas as amostras de ambos os casos, sem extrapolar
        # e sem perder os picos estreitos de um dos arquivos adaptativos.
        lo, hi = max(x[0], t[0]), min(x[-1], t[-1])
        eixo = np.union1d(x, t)
        eixo = eixo[(eixo >= lo) & (eixo <= hi)]
        incluir(nome, **{relogio: eixo}, filme_V=np.interp(eixo, x, y), detalhe_V=np.interp(eixo, t, z))

    for tag, filme, novo in [
        ("xq127", "nominal", "carga"),
        ("xq230", "rede230", "alta"),
        ("xq25", "limite", "dispersao"),
    ]:
        a, b = ler_csv(src, "pico_" + filme), ler_csv(micro, "pico_" + novo)
        comparar(
            tag, "apos_abertura_us", a["apos_abertura_us"], a["dreno"], b["apos_abertura_us"], b["dreno"]
        )
        if max(saida[tag]["filme_V"]) != max(a["dreno"]) or max(saida[tag]["detalhe_V"]) != max(b["dreno"]):
            raise ValueError(f"Pico omitido em {tag}")
    ac = ler_csv(micro, "filtro")
    for tag, primeira, segunda in [
        ("filtro5e80", "baixo", "alto"),
        ("filtro50", "medio", "troca"),
        ("filtro2", "assim", "inverso"),
    ]:
        incluir(tag, frequencia_Hz=ac["frequencia_Hz"], A_dB=ac[primeira + "_dB"], B_dB=ac[segunda + "_dB"])
    p = ler_csv(ti, "ciclos")
    for sufixo in ("", "b"):
        incluir(
            "opto" + sufixo,
            tempo_s=p["t_centro_s"],
            antes_V=p["pre" + sufixo + "_V"],
            depois_V=p["pos" + sufixo + "_V"],
        )
    ref = ler_csv(ti, "referencia")
    incluir("pino_REF", tempo_s=ref["tempo_s"], antes_V=ref["pre_ref7_V"], depois_V=ref["pos_ref7_V"])
    portas = ler_csv(ti, "portas")
    incluir("portas_TI", tempo_s=portas["tempo_s"], LO_V=portas["LO_V"], HO_SW_V=portas["HO_menos_SW_V"])
    rampa = ler_csv(ti, "lm_rampa")
    incluir("rampa_TI", tempo_s=rampa["tempo_s"], saida_V=rampa["v54_V"], SS_V=rampa["ss_V"])
    ini, fim = ler_csv(src, "degrau_nominal"), ler_csv(ti, "lm_carga")
    comparar("carga_TI", "tempo_s", ini["tempo_s"], ini["out54"], fim["tempo_s"], fim["v54_V"])
    h8 = ler_csv(ti, "comparar_h8")
    incluir("carga_h8", tempo_s=h8["t_centro_s"], base_V=h8["base_V"], h8_V=h8["h8_V"])
    gates = ler_csv(ti, "portas_h8")
    for tag, pino in [("h8_lo", "gl"), ("h8_ho", "gsu")]:
        incluir(
            tag,
            tempo_ns=gates["tempo_relativo_ns"],
            base_V=gates["base_" + pino + "_V"],
            h8_V=gates["h8_" + pino + "_V"],
        )
    retorno = src.parent / "retorno/resultados"
    for tag, arquivo, novo in [("retorno_coss", "modelos", "aq230"), ("retorno_dx", "supressor", "b230")]:
        r = ler_csv(retorno, arquivo)
        incluir(tag, tempo_ns=r["tempo_ns"], filme_V=r["a230_inversa_V"], detalhe_V=r[novo + "_inversa_V"])
    pr = ler_csv(retorno, "precisao")
    for tag, base, novo in [("passo_fixo", "a230", "a10"), ("passo_curva", "aq230", "aq5")]:
        incluir(
            tag,
            tempo_ns=pr["tempo_ns"],
            anterior_V=pr[base + "_inversa_V"],
            fino_V=pr[novo + "_inversa_V"],
        )
    d6 = ler_csv(retorno, "retificadores")
    for tag, suf in [("d6_filme", "230"), ("d6_coss", "q230"), ("d6_canal", "h230")]:
        incluir(
            tag,
            tempo_ns=d6["tempo_ns"],
            base_V=d6["a" + suf + "_inversa_V"],
            analogo_V=d6["at" + suf + "_inversa_V"],
        )
    sl = ler_csv(retorno, "comparar_sl")
    for tag, suf in [("sl_filme", "230"), ("sl_coss", "q230"), ("sl_canal", "h230")]:
        incluir(
            tag,
            tempo_ns=sl["tempo_ns"],
            base_V=sl["a" + suf + "_inversa_V"],
            sl_V=sl["as" + suf + "_inversa_V"],
        )
    dx = ler_csv(retorno, "supressor_fino")
    for tag, caso in [("dx100", "bq5"), ("dx111", "cq5")]:
        incluir(
            tag,
            tempo_ns=dx["tempo_ns"],
            reversa_V=dx[caso + "_inversa_V"],
            corrente_A=dx[caso + "_D11_A"],
        )
    portas = ler_csv(retorno, "chaves")
    for tag, no in [("porta_xq", "gsx_V"), ("dreno_xq", "dsx_V"), ("preto_xq", "inversa_V")]:
        incluir(
            tag, tempo_ns=portas["tempo_ns"], rapido_V=portas["ag230_" + no], lento_V=portas["ah230_" + no]
        )
    return saida


def acervo():
    with (ROOT / "fotos/microscopia.csv").open(encoding="utf-8-sig") as f:
        micros = list(csv.DictReader(f, delimiter=";"))
    fotos = {
        str(i): miniatura(FOTOS / f"{i:02d}.jpg", 2240 if i in [1, 5, 7, 8, 16, 18] else 1770)
        for i in range(1, 24)
    }
    # A foto 05 contém uma peça de ~1 mm usada no guia de fotos.
    fotos["5"] = miniatura(FOTOS / "05.jpg", 3840, 95)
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
        dados[n] = {
            "imagem": "data:image/webp;base64," + b64(bloco.tobytes()),
            "caixa": [round(float(v), 5) for v in (x0, y1, x1 - x0, y1 - y0)],
            "borda": borda.round(5).tolist(),
            "pares": int(r["inliers"]),
            "erro": float(r["erro_mediano_mm"]),
        }
    assert len(dados) == 13 and "7" in dados
    return dados


def principal():
    cena = (REV / "3d/UDR_09.glb").read_bytes()
    cad = json.loads((DADOS / "montagem.json").read_text())
    rota = json.loads((DADOS / "roteamento.json").read_text())
    fotos, micro = acervo()
    assert len(fotos) == 23 + len(micro) and len(cad["parts"]) == 119
    assert all((set(p["photos"]) <= set(fotos)) for p in cad["parts"].values())
    assert len(rota["tracks"]) == 583 and len(rota["vias"]) == 54
    icones = json.loads((LIB / "icons.json").read_text())
    with (DADOS / "terminais.csv").open() as f:
        pontos = list(csv.DictReader(f, delimiter=";"))
    reservas = {
        k: miniatura(REV / "3d" / (k + ".png"), 1450, 85)
        for k in ["frente", "verso", "explodida", "transformador"]
    }
    pacote = {
        "cad": cad,
        "rota": rota,
        "ensaios": amostras(),
        "fotos": fotos,
        "micro": micro,
        "alinhadas": alinhadas(),
        "pontos": pontos,
        "imagens": reservas,
        "icones": icones,
    }
    licencas = "\n\n".join(a.read_text() for a in sorted(LIB.glob("LICENSE-*.txt")))
    template = (PASTA / "index.html").read_text()
    dados_js = "const D=" + dados(pacote) + ";\nconst GLB='" + b64(cena) + "';"
    js = "\n\n".join(
        (PASTA / f).read_text() for f in ["modelo.js", "mapa.js", "curvas.js", "alvos.js", "app.js"]
    )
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
