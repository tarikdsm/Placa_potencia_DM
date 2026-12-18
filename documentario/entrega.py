"""Cria cópias locais com e sem faixas selecionáveis. Nunca envia arquivos."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import shutil
import subprocess
from pathlib import Path

from texto import BASE, DUR, FPS, LANG, OUT, WORK, script

MP4 = "UDR_20min_Multilingue.mp4"
IDIOMA = {
    "pt-BR": ("por", "Português (Brasil)"),
    "en": ("eng", "English"),
    "es": ("spa", "Español"),
    "zh-Hans": ("zho", "简体中文"),
    "ko": ("kor", "한국어"),
}
PLANO = json.loads((BASE / "montagem.json").read_text())["planos"]
AUDIO = LANG[:2]
FAIXA = 48000
assert FAIXA % FPS == 0


def capitulos(n=16):
    textos = script()
    res = []
    for ch in range(1, n + 1):
        bloco = [s for s in PLANO if s["ch"] == ch]
        legenda = next(s["title"] for s in textos if s["ch"] == ch)
        res.append((bloco[0]["a"], bloco[-1]["b"], legenda))
    assert res[0][0] == 0 and all(
        a == b for (_, b, _), (a, _, _) in itertools.pairwise(res)
    )
    if n == 16:
        assert res[-1][1] == DUR * FPS
    return res


def ffprobe(path):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def ffmpeg(file, *cmd):
    file = Path(file)
    temp = file.with_name(file.stem + ".temporario" + file.suffix)
    print(file.name, flush=True)
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, cmd), str(temp)],
        check=True,
    )
    os.replace(temp, file)


def rodape(i, l):
    code, name = IDIOMA[l]
    return [
        "-metadata:s:" + i,
        "language=" + code,
        "-metadata:s:" + i,
        "handler_name=" + name,
    ]


def audio(lg):
    return OUT / f"UDR_Audio_{lg}.flac"


def srt(lg):
    return BASE / "legendas" / f"UDR.{lg}.srt"


def yt(lg):
    return f"UDR_YouTube_{lg}.mp4"


def tamanhos(v, quadros):
    stream = next(x for x in ffprobe(v)["streams"] if x["codec_type"] == "video")
    assert (
        int(stream["nb_frames"]),
        stream["r_frame_rate"],
        stream["time_base"],
        stream["duration_ts"],
    ) == (quadros, "24/1", "1/24000", quadros * 1000), (v, stream)
    assert (
        stream["width"],
        stream["height"],
        stream["pix_fmt"],
        stream["color_space"],
    ) == (2560, 1440, "yuv420p", "bt709")


def sha(path: Path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def dublagem(lg, folder=OUT, frames=DUR * FPS):
    """Prepara o AAC uma só vez para o MP4, a faixa separada e o kit do Studio."""
    destino = folder / f"UDR_Dublagem_{lg}.m4a"
    cache = WORK / f"aac_{lg}_{frames}.json"
    opcoes = [
        "-map",
        "0:a:0",
        "-map_metadata",
        "-1",
        "-c:a",
        "aac",
        "-profile:a",
        "aac_low",
        "-b:a",
        "384k",
        "-ar",
        FAIXA,
        "-ac",
        "2",
        "-af",
        f"atrim=end_sample={frames * (FAIXA // FPS)}",
        *rodape("a:0", lg),
        "-movflags",
        "+faststart",
        "-movie_timescale",
        24000,
    ]
    origem = audio(lg)
    entrada = {"flac": sha(origem), "opcoes": opcoes}
    if (
        destino.exists()
        and cache.exists()
        and json.loads(cache.read_text()) == {**entrada, "aac": sha(destino)}
    ):
        return destino
    ffmpeg(destino, "-i", origem, *opcoes)
    (a,) = ffprobe(destino)["streams"]
    assert a["duration_ts"] == frames * (FAIXA // FPS) and a["time_base"] == "1/48000"
    cache.write_text(json.dumps({**entrada, "aac": sha(destino)}, ensure_ascii=False))
    return destino


def juntar(n=16):
    caps = capitulos(n)
    total = caps[-1][1]
    folder = OUT if n == 16 else WORK / "controle"
    folder.mkdir(parents=True, exist_ok=True)
    # As listas ficam ao lado dos segmentos para não depender da pasta do usuário.
    video = WORK / "video"
    for lg in AUDIO:
        lista = video / f"{lg}.ffconcat"
        lines = ["ffconcat version 1.0"]
        for ch, (a, b, _) in enumerate(caps, 1):
            v = video / f"{ch:02d}.{lg}.mp4"
            tamanhos(v, b - a)
            lines.extend([f"file '{v.name}'", f"duration {(b - a) / FPS:.9f}"])
        lista.write_text("\n".join(lines) + "\n")
        title = (
            "Por dentro da fonte do UniFi Dream Router"
            if lg == "pt-BR"
            else "Inside the UniFi Dream Router power supply"
        )
        target = folder / yt(lg)
        ffmpeg(
            target,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            lista,
            "-i",
            dublagem(lg, folder, total),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-video_track_timescale",
            24000,
            "-movie_timescale",
            24000,
            "-movflags",
            "+faststart",
            "-metadata",
            "title=" + title,
            *rodape("a:0", lg),
        )
        tamanhos(target, total)
    meta = WORK / "capitulos.ffmeta"
    data = [";FFMETADATA1", "title=Por dentro da fonte do UniFi Dream Router"]
    for a, b, name in caps:
        data.extend(
            [
                "[CHAPTER]",
                f"TIMEBASE=1/{FPS}",
                f"START={a}",
                f"END={b}",
                "title=" + name["pt-BR"],
            ]
        )
    meta.write_text("\n".join(data) + "\n")
    subs = []
    maps = []
    for j, lg in enumerate(LANG):
        subs.extend(["-i", srt(lg)])
        maps.extend(
            [
                "-map",
                f"{2 + j}:s:0",
                *rodape("s:" + str(j), lg),
                f"-disposition:s:{j}",
                "0",
            ]
        )
    md = str(2 + len(LANG))
    # Esta versão é para reprodução local. O Studio recebe o corte com apenas um áudio.
    ffmpeg(
        folder / MP4,
        "-i",
        folder / yt("pt-BR"),
        "-i",
        folder / "UDR_Dublagem_en.m4a",
        *subs,
        "-f",
        "ffmetadata",
        "-i",
        meta,
        "-map",
        "0:v:0",
        "-map",
        "0:a:0",
        "-map",
        "1:a:0",
        *maps,
        "-map_metadata",
        md,
        "-map_chapters",
        md,
        "-c:v",
        "copy",
        "-c:a",
        "copy",
        "-c:s",
        "mov_text",
        *rodape("a:0", "pt-BR"),
        *rodape("a:1", "en"),
        "-disposition:a:0",
        "default",
        "-disposition:a:1",
        "0",
        "-t",
        f"{total / FPS:.9f}",
        "-movie_timescale",
        24000,
        "-video_track_timescale",
        24000,
        "-movflags",
        "+faststart",
    )
    tamanhos(folder / MP4, total)
    if n == 16:
        for lg in LANG:
            shutil.copyfile(srt(lg), folder / srt(lg).name)
    return folder


def previa():
    n = capitulos(1)[0][1]
    for lg in AUDIO:
        estilo = "FontName=Noto Sans,FontSize=15.1,Bold=1,Outline=1.35,Shadow=0,MarginV=15,OutlineColour=&H00100503"
        filtro = f"scale=1280:720:flags=lanczos,subtitles=UDR.{lg}.srt:force_style='{estilo}',fade=t=out:st={n / FPS - 0.4583333:.2f}:d=0.45"
        os.chdir(BASE / "legendas")
        ffmpeg(
            OUT / f"UDR_Abertura_{lg}.mp4",
            "-i",
            WORK / "video" / f"01.{lg}.mp4",
            "-i",
            audio(lg),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            "-1",
            "-filter_threads",
            "2",
            "-vf",
            filtro,
            "-af",
            f"atrim=end_sample={n * (FAIXA // FPS)},afade=t=out:st={n / FPS - 0.7083333:.2f}:d=0.69",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-g",
            "48",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            FAIXA,
            "-ac",
            "2",
            *rodape("a:0", lg),
            "-movie_timescale",
            24000,
            "-video_track_timescale",
            24000,
            "-movflags",
            "+faststart",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    fase = p.add_mutually_exclusive_group()
    fase.add_argument("--previa", action="store_true")
    fase.add_argument(
        "--audio", action="store_true", help="prepara somente os dois áudios do Studio"
    )
    fase.add_argument(
        "--teste",
        type=int,
        choices=range(1, 16),
        metavar="N",
        help="monta apenas N capítulos na pasta temporária",
    )
    arg = p.parse_args()
    if arg.audio:
        for lg in AUDIO:
            dublagem(lg)
    elif arg.previa:
        previa()
    else:
        juntar(arg.teste or 16)
