"""Auditoria técnica. Use --completo para decodificar e medir o sinal entregue."""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import unicodedata
from collections import Counter

import numpy as np
from entrega import (
    AUDIO,
    FAIXA,
    FPS,
    IDIOMA,
    LANG,
    MP4,
    OUT,
    PLANO,
    WORK,
    audio,
    capitulos,
    ffprobe,
    srt,
    tamanhos,
    yt,
)
from texto import script, translations


def extrair(*cmd):
    return subprocess.check_output(list(map(str, cmd)))


def ffmpeg(file, *args):
    return extrair(
        "ffmpeg",
        "-nostdin",
        "-threads",
        4,
        "-v",
        "error",
        "-xerror",
        "-i",
        file,
        *args,
        "-",
    )


def tempo(txt):
    h, m, s, ms = map(int, re.split("[:,]", txt))
    return 3600000 * h + 60000 * m + 1000 * s + ms


def legendas(lg, n, video, idx):
    frases = [s for s in translations(script()) if s["ch"] <= n]

    # As traduções podem inverter a ordem ou escrever em algarismos números
    # ditos por extenso. Os valores já numéricos do original devem aparecer.
    def numeros(par):
        return Counter(re.findall(r"\d+(?:\.\d+)?", " ".join(par).replace(",", ".")))

    for f in frases:
        faltam = numeros(f["sub"]["pt-BR"]) - numeros(f["sub"][lg])
        assert not faltam, (f["key"], lg, faltam)
    words = [x for f in frases for x in f["sub"][lg]]
    src = srt(lg).read_text().strip().split("\n\n")[: len(words)]
    if video:
        extracted = (
            ffmpeg(video, "-map", f"0:s:{idx}", "-f", "srt")
            .decode()
            .replace("\r\n", "\n")
            .strip()
            .split("\n\n")
        )
        for a, b in zip(src, extracted, strict=True):
            assert a == b, (lg, a, b)
    last = 0
    cps = 0
    minimo = 10**6
    maxline = 0
    diferencas = []
    for i, (body, txt) in enumerate(zip(src, words, strict=True)):
        num, times, *rows = body.splitlines()
        assert int(num) == i + 1 and 1 <= len(rows) <= 2, (lg, num)
        assert not re.search("[<>�{}]", " ".join(rows)), (lg, num)
        ini, end = map(tempo, times.split(" --> "))
        assert last <= ini < end and 970 <= end - ini <= 8000, (lg, num, ini, end)
        shot = PLANO[i // 2]
        assert ini >= round(shot["a"] * 1000 / FPS) and end <= round(
            shot["b"] * 1000 / FPS
        ), (lg, num)
        if lg in shot["voz"]:
            dif = ini - round(shot["voz"][lg][i % 2] * 1000)
            assert abs(dif) <= 250, (lg, num, dif)
            diferencas.append(dif)
        assert "".join(txt.split()) == "".join("".join(rows).split()), (
            lg,
            num,
            txt,
            rows,
        )
        maxline = max(
            maxline,
            *[
                sum(
                    2 if unicodedata.east_asian_width(c) in ("W", "F") else 1
                    for c in line
                )
                for line in rows
            ],
        )
        cps = max(cps, 1000 * len(txt) / (end - ini))
        minimo = min(minimo, end - ini)
        last = end
    assert cps <= 21.1 and maxline <= 46, (lg, cps, maxline)
    info = {
        "eventos": len(src),
        "duracao_minima_ms": minimo,
        "colunas": maxline,
        "caracteres_s_pico": round(cps, 2),
    }
    if diferencas:
        info["inicio_legenda_menos_inicio_fala_ms"] = [
            min(diferencas),
            max(diferencas),
        ]
    return info


def cronologia(file, frames, passo=1000):
    raw = extrair(
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_packets",
        "-of",
        "csv=p=0",
        "-show_entries",
        "packet=pts,dts,duration",
        file,
    )
    data = [tuple(map(int, line.split(b",")[:3])) for line in raw.splitlines() if line]
    assert len(data) == frames
    pts, dts, dur = zip(*data)
    assert sorted(pts) == list(range(0, frames * passo, passo)), file
    assert Counter(dur) == {passo: frames} and np.all(np.diff(dts) == passo), file
    return True


def check_audio(s, lg, frames):
    assert (s["codec_name"], s["profile"], s["sample_rate"], s["channel_layout"]) == (
        "aac",
        "LC",
        "48000",
        "stereo",
    ), s
    assert (
        s["time_base"] == "1/48000"
        and s["duration_ts"] == frames * FAIXA // FPS
        and s["start_pts"] == 0
    ), s
    assert s["tags"]["language"] == IDIOMA[lg][0], s


def informacoes(file):
    d = ffprobe(file)
    meta = [d["format"].get("tags", {})] + [s.get("tags", {}) for s in d["streams"]]
    assert not re.search(
        r"\b(gps|location|serial|author|device|artist|owner|account|creation_time|email|make|model)\b|/home/|@",
        json.dumps(meta),
        re.IGNORECASE,
    ), meta
    if file.suffix in (".mp4", ".m4a"):
        with file.open("rb") as src:
            data = src.read(512)
            assert b"moov" in data and (
                b"mdat" not in data or data.index(b"moov") < data.index(b"mdat")
            )
    return d


def digest(file, st):
    # Hash do fluxo comprimido. Um único bit diferente impede reaproveitar uma verificação.
    return ffmpeg(
        file, "-map", f"0:{st}", "-c", "copy", "-f", "hash", "-hash", "sha256"
    ).strip()


def validar_video(file, frames, caps, langs, subs=()):
    data = informacoes(file)
    streams = data["streams"]
    v = streams[0]
    assert v["codec_name"] == "h264" and v["profile"] == "High" and v["start_pts"] == 0
    assert v["field_order"] == "progressive" and v["sample_aspect_ratio"] == "1:1"
    assert (
        v["color_primaries"] == v["color_transfer"] == "bt709"
        and v["color_range"] == "tv"
    )
    assert math.isclose(
        float(data["format"]["duration"]), frames / FPS, abs_tol=0.000001
    )
    tamanhos(file, frames)
    cronologia(file, frames)
    assert sum(s["codec_type"] == "audio" for s in streams) == len(langs)
    assert len(streams) == len(langs) + len(subs) + (2 if caps else 1)
    for j, lg in enumerate(langs):
        check_audio(streams[1 + j], lg, frames)
        assert streams[1 + j]["disposition"]["default"] == int(j == 0)
    assert len(data["chapters"]) == len(caps)
    for ch, (a, b, titles) in zip(data["chapters"], caps, strict=True):
        assert (
            round(float(ch["start_time"]) * FPS) == a
            and round(float(ch["end_time"]) * FPS) == b
        )
        assert titles["pt-BR"] == ch["tags"]["title"]
    for j, lg in enumerate(subs):
        s = streams[1 + len(langs) + j]
        assert s["codec_name"] == "mov_text" and s["tags"]["language"] == IDIOMA[lg][0]
    return {
        "quadros": frames,
        "duracao_s": frames / FPS,
        "idiomas": langs,
        "capitulos": len(caps),
        "bytes": file.stat().st_size,
        "video_kbit_s": round(int(v["bit_rate"]) / 1000),
    }


def decodificar(file, frames):
    log = WORK / (file.stem + ".controle.log")
    # O detector indica trechos para inspeção. Cartelas estáveis podem ser intencionais.
    vf = (
        "scale=480:-2:flags=area,blackframe=amount=99:threshold=20,"
        "blackdetect=d=0.65:pic_th=0.987:pix_th=0.038,freezedetect=n=-55dB:d=3"
    )
    with log.open("w") as out:
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-hide_banner",
                "-nostats",
                "-xerror",
                "-v",
                "info",
                "-threads",
                "4",
                "-i",
                file,
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-filter_threads",
                "2",
                "-vf",
                vf,
                "-af",
                "ebur128=peak=true:framelog=verbose",
                "-f",
                "null",
                "-",
            ],
            stderr=out,
            check=True,
        )
    msg = log.read_text()
    lidos = int(re.findall(r"frame=\s*(\d+)", msg)[-1])
    assert lidos == frames, (file, lidos, frames)
    assert "black_start" not in msg, log
    # Só as duas prévias usam um fade para preto nos 450 ms finais.
    pretos = [int(i) for i in re.findall(r"frame:(\d+) pblack:", msg)]
    assert all(
        file.name.startswith("UDR_Abertura_")
        and frames - round(0.45 * FPS) <= i < frames
        for i in pretos
    ), (log, pretos)
    level = float(re.findall(r"I:\s*(-?[\d.]+) LUFS", msg)[-1])
    peak = float(re.findall(r"Peak:\s*(-?[\d.]+) dBFS", msg)[-1])
    freezes = re.findall(r"freeze_start:\s*([\d.]+)", msg)
    assert -17 < level < -13 and peak < -0.7, (file, level, peak)
    return {
        "quadros_decodificados": lidos,
        "quadros_pretos": pretos,
        "integrada_LUFS": level,
        "pico_dBTP": peak,
        "planos_estaveis_s": freezes,
    }


def comparar_som(file, lg, frames):
    """Compara cada plano em estéreo com o FLAC, sem compensar eventuais atrasos."""
    por_quadro = FAIXA // FPS

    def pcm(arquivo):
        return subprocess.Popen(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(arquivo),
                "-map",
                "0:a:0",
                "-af",
                f"atrim=end_sample={frames * por_quadro}",
                "-f",
                "f32le",
                "-",
            ],
            stdout=subprocess.PIPE,
        )

    def ler(proc, n):
        x = np.frombuffer(proc.stdout.read(n * 2 * 4), dtype="<f4")
        assert len(x) == n * 2
        return x.reshape(-1, 2)

    pares = []
    fim = 0
    with pcm(audio(lg)) as original, pcm(file) as destino:
        for plano in PLANO:
            if plano["a"] == frames:
                break
            assert fim == plano["a"] < plano["b"] <= frames
            fim = plano["b"]
            n = (fim - plano["a"]) * por_quadro
            src, dst = ler(original, n), ler(destino, n)
            for canal in (0, 1):
                r = float(np.corrcoef(src[:, canal], dst[:, canal])[0, 1])
                assert r > 0.98, (file, plano["key"], canal, r)
                pares.append(r)
        assert fim == frames
        for proc in (original, destino):
            assert proc.stdout.read(1) == b"" and proc.wait() == 0
    return {
        "planos": len(pares) // 2,
        "amostras_por_canal": fim * por_quadro,
        "correlacao_minima": round(min(pares), 6),
        "correlacao_mediana": round(float(np.median(pares)), 6),
    }


def auxiliares():
    """Verifica também a abertura, os Shorts, as traduções, os títulos e as capas."""
    from chamada import MONTAGEM, TMP, texto
    from pacote import CAPAS
    from PIL import Image
    from youtube import REPO, YOUTUBE, marca

    resumo = {}
    cortes = json.loads(MONTAGEM.read_text())
    cenas = list(texto())
    assert len(cenas) == len(cortes) == 9 and cortes[-1]["b"] == 40 * FPS
    ab = capitulos(1)[0][1]
    for lg in AUDIO:
        for tipo, w, h, frames in (
            ("Short", 1080, 1920, 40 * FPS),
            ("Abertura", 1280, 720, ab),
        ):
            file = OUT / f"UDR_{tipo}_{lg}.mp4"
            v, a = informacoes(file)["streams"]
            assert (v["width"], v["height"], int(v["nb_frames"])) == (w, h, frames)
            assert (v["codec_name"], v["profile"], v["field_order"]) == (
                "h264",
                "High",
                "progressive",
            )
            assert (
                v["r_frame_rate"] == f"{FPS}/1"
                and v["pix_fmt"] == "yuv420p"
                and v["color_space"] == "bt709"
            )
            numer, den = map(int, v["time_base"].split("/"))
            assert den % (numer * FPS) == 0
            cronologia(file, frames, den // (numer * FPS))
            check_audio(a, lg, frames)
            resumo[file.name] = {
                "quadros": frames,
                "resolucao": [w, h],
                **decodificar(file, frames),
            }
            print(file.name, resumo[file.name], flush=True)
    for nome in CAPAS:
        capa = OUT / nome
        with Image.open(capa) as img:
            assert img.size == (3840, 2160) and img.format == "JPEG"
            assert len(img.getexif()) == 0 and "xmp" not in img.info
            img.verify()
        assert capa.stat().st_size < 2 * 1024**2
    resumo["capas"] = len(CAPAS)
    resumo["short_legendas"] = {}
    resumo["transcricoes"] = {}
    for lg in LANG:
        path = YOUTUBE / lg
        texto_longo = (path / "descricao.txt").read_text()
        assert texto_longo.split().count(REPO) == 1
        indice = [
            line for line in texto_longo.splitlines() if re.match(r"^\d\d:\d\d ", line)
        ]
        assert indice == [f"{marca(a)} {t[lg]}" for a, b, t in capitulos()]
        linhas = (YOUTUBE.parent / f"transcricao.{lg}.md").read_text().splitlines()
        assert [
            l[3:].replace(" · ", " ", 1) for l in linhas if l.startswith("## ")
        ] == indice
        paragrafos = [l for l in linhas if l and not l.startswith("#")]
        assert len(paragrafos) == len(PLANO)
        blocos = srt(lg).read_text().strip().split("\n\n")
        texto = "".join("".join(b.splitlines()[2:]) for b in blocos)
        assert "".join("".join(paragrafos).split()) == "".join(texto.split())
        resumo["transcricoes"][lg] = len(paragrafos)
        titulos = (path / "titulos.txt").read_text().splitlines()
        assert len(set(titulos)) == 3 and all(1 <= len(t) <= 100 for t in titulos)
        assert 0 < len(texto_longo) <= 5000
        blocks = (TMP / f"Short.{lg}.srt").read_text().strip().split("\n\n")
        assert len(blocks) == len(cortes) * 2
        max_cps = 0
        for i, block in enumerate(blocks):
            num, times, *rows = block.splitlines()
            ini, end = map(tempo, times.split(" --> "))
            plano = cortes[i // 2]
            corte = plano["tempos"].get(lg, plano["corte"])
            x, y = (plano["a"], corte) if i % 2 == 0 else (corte, plano["b"])
            assert (ini, end) == (round(x * 1000 / FPS), round(y * 1000 / FPS) - 34)
            assert 1 <= len(rows) <= 2 and int(num) == i + 1 and end - ini > 1000
            original = cenas[i // 2]["sub"][lg][i % 2]
            assert "".join(original.split()) == "".join("".join(rows).split())
            max_cps = max(max_cps, 1000 * len(original) / (end - ini))
        assert max_cps <= 20, (lg, max_cps)
        resumo["short_legendas"][lg] = {
            "eventos": len(blocks),
            "caracteres_s_pico": round(max_cps, 2),
        }
    (WORK / "extras.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n"
    )
    print("Títulos, descrições, capítulos, chamadas, legendas e capas conferidos")
    return resumo


def conferir(n=16, full=False):
    caps = capitulos(n)
    frames = caps[-1][1]
    path = OUT if n == 16 else WORK / "controle"
    multi = path / MP4
    out = {}
    out[MP4] = validar_video(multi, frames, caps, AUDIO, LANG)
    out["legendas"] = {lg: legendas(lg, n, multi, j) for j, lg in enumerate(LANG)}
    print("Legendas, capítulos e tempos conferidos", flush=True)
    assert digest(multi, "v:0") == digest(path / yt("pt-BR"), "v:0")
    for i, lg in enumerate(AUDIO):
        print("Conferindo", lg, flush=True)
        file = path / yt(lg)
        r = out[yt(lg)] = validar_video(file, frames, [], [lg])
        dublagem = path / f"UDR_Dublagem_{lg}.m4a"
        check_audio(informacoes(dublagem)["streams"][0], lg, frames)
        assert digest(file, "a:0") == digest(multi, f"a:{i}") == digest(dublagem, "a:0")
        original = informacoes(audio(lg))["streams"][0]
        assert (
            original["codec_name"] == "flac"
            and original["channel_layout"] == "stereo"
            and int(original["sample_rate"]) == FAIXA
            and original["duration_ts"] == PLANO[-1]["b"] * FAIXA // FPS
        )
        r["comparacao_flac"] = comparar_som(file, lg, frames)
        if full:
            r.update(decodificar(file, frames))
        print(json.dumps(r, ensure_ascii=False), flush=True)
    for i in range(1, n + 1):
        log = WORK / "video" / f"{i:02d}.json"
        if log.exists() and (alerts := json.loads(log.read_text())):
            print("Rever", i, alerts[:8])
    if full:
        (WORK / ("qualidade.json" if n == 16 else "amostra.json")).write_text(
            json.dumps(out, indent=2, ensure_ascii=False) + "\n"
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completo", action="store_true")
    parser.add_argument("--teste", type=int, choices=range(1, 16), metavar="N")
    parser.add_argument(
        "--extras",
        action="store_true",
        help="confere as prévias, as capas e os textos do Studio",
    )
    args = parser.parse_args()
    if args.extras:
        auxiliares()
    else:
        conferir(args.teste or 16, args.completo)
