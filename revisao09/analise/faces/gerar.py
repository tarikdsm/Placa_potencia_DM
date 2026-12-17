"""Publica o comparador com fotos nativas, resultados e coordenadas no mesmo sistema do KiCad."""

import argparse
import base64
import hashlib
import html
import io
import json
import re

import numpy as np
from medir import ANCORAS, DIR, FOTOS, REV, homografia, ler, matrizes
from PIL import Image

DESTINO = DIR.parent / "Frente_e_verso.html"
VENDOR = REV.parent / "visualizador/vendor"


def compacto(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("</", "<\\/")


def b64(data):
    return base64.b64encode(data).decode("ascii")


def sem_metadados(caminho):
    """Dispensa APP1, APP13 e COM sem recodificar os coeficientes da foto."""
    data = caminho.read_bytes()
    if not data.startswith(b"\xff\xd8"):
        raise ValueError(caminho)
    out = bytearray(data[:2])
    i = 2
    while data[i : i + 2] != b"\xff\xda":
        if data[i] != 0xFF:
            raise ValueError(caminho)
        tam = int.from_bytes(data[i + 2 : i + 4], "big")
        if tam < 2 or i + 2 + tam >= len(data):
            raise ValueError(caminho)
        j = i + tam + 2
        if data[i + 1] not in (0xE1, 0xED, 0xFE):
            out.extend(data[i:j])
        i = j
    out.extend(data[i:])
    # A base de cálculo é a grade de pixels nativos. Uma rotação EXIF seria um erro.
    with Image.open(caminho) as a, Image.open(io.BytesIO(out)) as b:
        if (
            a.getexif().get(274, 1) != 1
            or b.getexif()
            or set(b.info) & {"exif", "photoshop", "comment", "xmp"}
        ):
            raise ValueError(f"Conferir metadados de {caminho}")
        if a.size != b.size or a.mode != b.mode or a.tobytes() != b.tobytes():
            raise ValueError(f"O plano de pixels mudou em {caminho}")
        tamanho = list(a.size)
    return tamanho, "data:image/jpeg;base64," + b64(out)


def fotos():
    banco = {}
    for n, h in sorted(matrizes().items()):
        (w, a), url = sem_metadados(FOTOS / f"{n:02}.jpg")
        canto = [[0, 0], [w, 0], [w, a], [0, a]]
        if min(np.c_[canto, np.ones(4)] @ h[2]) <= 0:
            raise ValueError(f"Conferir plano de projeção da foto {n}")
        banco[n] = {
            "face": "F" if n in ANCORAS else "B",
            "w": w,
            "h": a,
            "m": h.ravel().tolist(),
            "limites": homografia(h, canto).tolist(),
            "url": url,
        }
    return banco


def micrografias():
    """Reutiliza as versões giradas para leitura que já acompanham o modelo 3D."""
    dados = (REV / "3d/Inspecao_UDR.html").read_text()
    urls = dict(re.findall(r'"(M\d\d)":"(data:image/webp;base64,[a-zA-Z0-9+/=]+)"', dados))
    leitura = ler(FOTOS.parent / "microscopia.csv")
    if set(urls) != {m["id"] for m in leitura}:
        raise ValueError("Confira o acervo da inspeção 3D")
    itens = {}
    for m in leitura:
        arquivo = FOTOS / "Dino-lite" / m["arquivo"]
        if hashlib.sha256(arquivo.read_bytes()).hexdigest() != m["sha256"].lower():
            raise ValueError(arquivo)
        itens[m["id"]] = {
            "refs": m["referencias"].split(","),
            "texto": m["marcacao"],
            "nota": m["interpretação"],
            "url": urls[m["id"]],
        }
    return itens


def ponto(r):
    return [float(r[k]) for k in ("x_mm", "y_mm")]


def conteudo():
    obs = json.loads((DIR / "leitura.json").read_text())
    rotas = json.loads((REV / "dados/roteamento.json").read_text())
    nova = json.loads((DIR / "variacao.json").read_text())
    pecas = ler(REV / "dados/inventario.csv")
    pads = ler(REV / "dados/pinos.csv")
    fotos_placa = fotos()
    pinos = {}
    for r in pads:
        ref = r["ref.pino"]
        pinos[ref] = {
            "p": ponto(r),
            "solda": r["solda"],
            "nome": r["nome"],
            "rede": r["rede_do_modelo"],
            "vinculo": r["vinculo_local"],
            "furo": float(r["furo_mm"] or 0),
        }
    inventario = {
        r["ref"]: {
            "p": ponto(r),
            "face": r["face"],
            "estado": r["estado"],
            "valor": r["leitura"],
            "nota": r["evidencia"],
            "largura": float(r["larg_mm"]),
            "altura": float(r["alt_mm"]),
            "angulo": float(r["rot_graus"]),
            "bloco": r["bloco"],
        }
        for r in pecas
    }
    referencias = {}
    desvios = []
    for r in ler(DIR / "referencias.csv"):
        tag = r["ponto"]
        titulo, nota, frente, verso, dx, dy = obs["pontos"][tag]
        erro = float(r["distancia_centros_mm"]) if r["distancia_centros_mm"] else None
        if erro is not None:
            desvios.append(erro)
        referencias[tag] = {
            "p": ponto(r),
            "titulo": titulo,
            "nota": nota,
            "frente": frente,
            "verso": verso,
            "offset": [dx, dy],
            "erro": erro,
            "nF": int(r["n_frente"]),
            "nB": int(r["n_verso"]),
        }
    isoladas = {
        "S" + r["solda"]: {
            "p": [float(r["x"]), float(r["y"])],
            "diametro": float(r["ilha"]),
            "nota": r["observacao"],
        }
        for r in ler(REV / "dados/terminais.csv")
        if r["ref"] == "-"
    }
    if set(isoladas) != {"S34"}:
        raise ValueError("Rever marcas sem terminal")
    centros = {}
    for r in ler(DIR / "centros.csv"):
        centros.setdefault(int(r["foto"]), {})[r["ponto"]] = ponto(r)
    eixos = {}
    for r in ler(DIR / "diagonal.csv"):
        if float(r["contraste_minimo"]) == 8 and float(r["eixo_y_menos_x"]) == 44.72:
            n = int(r["foto"])
            eixos[n] = {
                "p": [ponto(d) for d in ler(DIR / "eixos.csv") if int(d["foto"]) == n],
                "y": [float(r[k]) for k in ("y_em_x13_45_mm", "y_em_x16_70_mm")],
            }
            if len(eixos[n]["p"]) != int(r["perfis_aceitos"]):
                raise ValueError(f"Perfis da foto {n}")
    if (len(inventario), len(pinos), len(fotos_placa), len(referencias)) != (119, 313, 16, 9):
        raise ValueError("Rever os totais no comparador")
    return {
        "fotos": fotos_placa,
        "micro": micrografias(),
        "pecas": inventario,
        "pinos": pinos,
        "isoladas": isoladas,
        "rotas": {k: rotas[k] for k in ("tracks", "vias")},
        "nova": nova,
        "marcas": referencias,
        "centros": centros,
        "faixas": obs["faixas"],
        "eixos": eixos,
        "estatistica": {"n": len(desvios), "mediana": float(np.median(desvios)), "max": max(desvios)},
    }


def construir():
    template = (DIR / "modelo.html").read_text()
    icons = json.loads((VENDOR / "icons.json").read_text())

    def icone(m):
        return (
            '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + icons[m[1]] + "</svg>"
        )

    template = re.sub(r"@@icone:([a-z0-9-]+)@@", icone, template)
    licencas = "\n\n".join(
        (VENDOR / f"LICENSE-{nome}.txt").read_text() for nome in ("lucide", "manrope", "plex")
    )
    css = (DIR / "estilo.css").read_text()
    for nome in ("manrope", "plex"):
        css = css.replace(
            "@@" + nome + "@@", "data:font/woff2;base64," + b64((VENDOR / (nome + ".woff2")).read_bytes())
        )
    for tag, valor in {
        "css": css,
        "app": (DIR / "app.js").read_text(),
        "licencas": html.escape(licencas),
        "dados": compacto(conteudo()),
    }.items():
        if template.count("@@" + tag + "@@") != 1:
            raise ValueError(tag)
        template = template.replace("@@" + tag + "@@", valor)
    if "@@" in template:
        raise ValueError("Ainda há marcadores no arquivo final")
    return template.encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conferir", action="store_true", help="Reconstruir em memória e comparar")
    args = parser.parse_args()
    res = construir()
    if args.conferir:
        if DESTINO.read_bytes() != res:
            raise SystemExit("Comparador desatualizado. Execute ./dm faces --gerar")
    else:
        DESTINO.write_bytes(res)
    print(f"{DESTINO.name} • {len(res)} bytes • {hashlib.sha256(res).hexdigest()}")
