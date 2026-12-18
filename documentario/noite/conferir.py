"""Validação de vídeo, som, tempos, textos, áreas seguras e QR do Short."""

import json
import re
import subprocess
from collections import Counter

import cv2
import numpy as np
from arquivos import CODES, MULTI, YT, kit
from base import (
    AQUI,
    AUDIO,
    CANAL,
    DUR,
    FPS,
    LANG,
    OUT,
    REPO,
    TMP,
    TOTAL,
    YOUTUBE,
    roteiro,
)
from curvas import DIF, curva
from edicao import width
from trilha import nivel


def run(*args):
    return subprocess.check_output(args, stderr=subprocess.STDOUT)


def digest(f, sel):
    return run(
        "ffmpeg",
        "-loglevel",
        "error",
        "-i",
        f,
        "-map",
        sel,
        "-c",
        "copy",
        "-f",
        "hash",
        "-hash",
        "sha256",
        "-",
    ).strip()


def probe(f, sons, subs):
    d = json.loads(
        run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f)
    )
    streams = d["streams"]
    assert len(streams) == 1 + len(sons) + len(subs)
    v = streams[0]
    assert (
        v["codec_name"] == "h264"
        and v["r_frame_rate"] == f"{FPS}/1"
        and int(v["nb_frames"]) == TOTAL
    )
    assert (
        v["width"] == 1080 and v["height"] == 1920 and v["sample_aspect_ratio"] == "1:1"
    )
    assert v["pix_fmt"] == "yuv420p" and all(
        v[k] == "bt709" for k in ("color_space", "color_transfer", "color_primaries")
    )
    assert float(d["format"]["duration"]) == DUR and float(v["duration"]) == DUR
    for st, lg in zip(streams[1:], [*sons, *subs], strict=True):
        assert st["tags"]["language"] == CODES[lg]
        if st["codec_type"] == "audio":
            assert (
                st["codec_name"] == "aac"
                and st["channels"] == 2
                and st["sample_rate"] == "48000"
            )
            assert float(st["duration"]) == DUR and float(st["start_time"]) == 0.0
        else:
            assert st["codec_name"] == "mov_text"
    for st in [d["format"], *streams]:
        for k in st.get("tags", {}):
            assert not re.search(
                "gps|location|owner|device|serial|author|creation_time",
                k,
                re.IGNORECASE,
            )
    for i, lg in enumerate(sons):
        assert digest(f, f"0:a:{i}") == digest(OUT / f"UDR_Noite_{lg}.m4a", "0:a:0")
    return {
        "quadros": TOTAL,
        "segundos": DUR,
        "fps": FPS,
        "tamanho": [1080, 1920],
        "audio": list(sons),
        "legendas": list(subs),
        "bytes": f.stat().st_size,
    }


def legendas(lg, idx):
    f = OUT / f"UDR_Noite.{lg}.srt"
    assert f.read_bytes() == (AQUI / "legendas" / f.name).read_bytes()
    text = f.read_text().strip()
    dec = (
        run(
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            MULTI,
            "-map",
            f"0:s:{idx}",
            "-f",
            "srt",
            "-",
        )
        .decode()
        .strip()
        .replace("\r", "")
    )
    assert dec == text, (lg, dec[-96:])
    anterior = -1
    plan = json.loads((AQUI / "montagem.json").read_text())
    falas = [s for row in roteiro() for s in row["sub"][lg]]
    entradas = text.split("\n\n")
    assert len(entradas) == len(falas) == 24
    maxcps = 0
    minms = 99999
    for j, bloco in enumerate(entradas):
        n, tempo, *linhas = bloco.splitlines()
        assert int(n) == j + 1 and len(linhas) <= 2
        assert max(width(x) for x in linhas) <= 30
        assert ("" if lg == "zh-Hans" else " ").join(linhas) == falas[j]
        a, b = [
            int(m) * 60000 + int(s) * 1000 + int(ms)
            for m, s, ms in re.findall(r"00:(\d{2}):(\d{2}),(\d{3})", tempo)
        ]
        assert anterior < a < b <= DUR * 1000 and b - a >= 1050
        if lg in AUDIO:
            start = plan[j // 2]["voz"][lg][j % 2]
            assert abs(start - a / 1000) < 0.29, (lg, n, start, a / 1000)
        minms = min(minms, b - a)
        maxcps = max(maxcps, len(falas[j]) * 1000 / (b - a))
        anterior = b
    assert maxcps <= 19
    return {
        "entradas": len(entradas),
        "duracao_minima_ms": minms,
        "caracteres_s_max": round(maxcps, 2),
    }


def imagem():
    c = cv2.VideoCapture(str(YT))
    n = 0
    prev = None
    parada = 0
    maior = 0
    qr = Counter()
    det = cv2.QRCodeDetector()
    leituras = {int((45.27 + 0.5 * i) * FPS) for i in range(9)}
    niveis = []
    while True:
        ok, im = c.read()
        if not ok:
            break
        pequeno = cv2.cvtColor(
            cv2.resize(im, (144, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY
        )
        niveis.append(np.count_nonzero(pequeno > 48) / pequeno.size)
        if prev is not None and cv2.absdiff(pequeno, prev).mean() < 0.12:
            parada += 1
        else:
            parada = 0
        maior = max(maior, parada)
        prev = pequeno
        if n in leituras:
            for w in (1080, 720, 540, 360):
                f = cv2.resize(im, (w, w * 16 // 9), interpolation=cv2.INTER_AREA)
                alvo = det.detectAndDecode(f)[0]
                if alvo:
                    assert alvo == REPO
                    qr[w] += 1
        n += 1
    c.release()
    print(
        "Quadros",
        n,
        "fração mínima acima de 48/255",
        min(niveis),
        "estáveis",
        maior,
        "QR",
        dict(qr),
        flush=True,
    )
    assert n == TOTAL and maior < 0.8 * FPS and min(niveis) > 0.004
    assert all(qr[w] >= 8 for w in [1080, 720, 540, 360])
    return {
        "decodificados": n,
        "estaveis_seguidos": maior,
        "leituras_QR_por_largura": dict(qr),
        "amostras_QR_por_largura": len(leituras),
        "destino": REPO,
    }


def conferir():
    from PIL import Image

    with Image.open(OUT / "UDR_Noite_Capa.jpg") as img:
        assert img.size == (2160, 3840) and not img.getexif()
    with Image.open(AQUI / "capa.jpg") as img:
        assert img.size == (540, 960) and not img.getexif()
    report = {"id_longo": YOUTUBE, "canal": CANAL}
    report["videos"] = {
        YT.name: probe(YT, ["en"], []),
        MULTI.name: probe(MULTI, AUDIO, LANG),
    }
    assert digest(YT, "0:v:0") == digest(MULTI, "0:v:0")
    report["legendas"] = {lg: legendas(lg, j) for j, lg in enumerate(LANG)}
    mix = {}
    for lg in AUDIO:
        med, pk = nivel(OUT / f"UDR_Noite_{lg}.m4a")
        assert -16 <= med <= -14 and pk <= -1.25
        mix[lg] = {"LUFS": med, "pico_dBTP": pk}
    report["audio"] = mix
    report["minimos_simulados_V"] = {str(n): round(curva(n)[3], 5) for n in [22, 54]}
    report["distancia_dos_minimos_ms"] = round(DIF, 5)
    assert not json.loads((TMP / "tipos.json").read_text())
    report["imagem"] = imagem()
    (AQUI / "qualidade.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )
    kit()


if __name__ == "__main__":
    conferir()
