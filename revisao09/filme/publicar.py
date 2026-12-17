"""Produção local dos dois MP4 e checagem de vídeo, áudio, capítulos e legendas."""

import json
import os
import subprocess
import sys
from hashlib import sha256

import numpy as np
from trilha import BASE, CAP, DADOS, FPS, MIX, WORK, nivel

DEST = BASE.parents[1] / "resultados"
DEST.mkdir(exist_ok=True)
SRT = BASE / "Por_dentro_da_fonte.pt-BR.srt"


def hash_arquivo(path):
    h = sha256()
    with path.open("rb") as arq:
        for block in iter(lambda: arq.read(262144), b""):
            h.update(block)
    return h.hexdigest()


def sondar(path):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_chapters",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def listas(cc=False):
    pasta = WORK / "quadros"
    textos = ["ffconcat version 1.0"]
    suffix = "_cc" if cc else ""
    for n, cenas in CAP.items():
        file = pasta / (f"{n:02d}" + suffix + ".mp4")
        v = sondar(file)["streams"][0]
        tamanho = cenas[-1]["fim"] - cenas[0]["inicio"]
        assert int(v["nb_frames"]) == tamanho, (file, v["nb_frames"], tamanho)
        assert v["width"] == 1920 and v["height"] == 1080 and v["r_frame_rate"] == "24/1"
        textos.extend([f"file {file.name}", f"duration {tamanho / FPS:.9f}"])
    playlist = pasta / ("arquivo" + suffix + ".ffconcat")
    playlist.write_text("\n".join(textos) + "\n")
    return playlist


def audio():
    som = WORK / "Som.m4a"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            str(MIX),
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-metadata:s:a:0",
            "language=por",
            "-metadata:s:a:0",
            "handler_name=Português (Brasil)",
            str(som),
        ],
        check=True,
    )
    return som


def nome(cc):
    return DEST / ("Por_dentro_da_fonte" + ("_legendado" if cc else "") + ".mp4")


def exporta(som, cc):
    seq = listas(cc)
    path = nome(cc)
    dest = path.with_suffix(".gravando.mp4")
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        str(seq),
        "-i",
        str(som),
        "-f",
        "ffmetadata",
        "-i",
        str(BASE / "capitulos.ffmeta"),
    ]
    if not cc:
        args += ["-i", str(SRT)]
    args += [
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_chapters",
        "2",
        "-map_metadata",
        "2",
        "-c:v",
        "copy",
        "-c:a",
        "copy",
        "-video_track_timescale",
        "24000",
        "-metadata",
        "artist=Projeto Placa_potencia_DM",
        "-metadata",
        "album=Engenharia reversa da placa 11-03259-07",
        "-metadata",
        "comment=Reconstrução independente. Tensões calculadas em simulação. Narração sintética em português do Brasil.",
        "-metadata:s:v:0",
        "handler_name=Por dentro da fonte • Full HD",
        "-metadata:s:a:0",
        "language=por",
        "-metadata:s:a:0",
        "handler_name=Português (Brasil) • Estéreo",
    ]
    if not cc:
        args += [
            "-map",
            "3:s:0",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=por",
            "-disposition:s:0",
            "default",
            "-metadata:s:s:0",
            "handler_name=Português (Brasil)",
        ]
    args += ["-movflags", "+faststart", "-movie_timescale", "24000", str(dest)]
    subprocess.run(args, check=True)
    os.replace(dest, path)
    print(path, flush=True)


def subs(text):
    pacotes = text.strip().replace("\r", "").replace("\ufeff", "").split("\n\n")

    def ms(z):
        h, m, s = z.replace(",", ".").split(":")
        return 3600000 * int(h) + 60000 * int(m) + round(float(s) * 1000)

    return [
        (ms(a), ms(b), "\n".join(txt).strip())
        for h, time, *txt in (t.split("\n") for t in pacotes)
        for a, b in [time.split(" --> ")]
    ]


def verifica(cc):
    path = nome(cc)
    d = sondar(path)
    v, a = d["streams"][:2]
    length = DADOS["total"] / FPS
    assert v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["color_space"] == "bt709"
    assert v["width"] == 1920 and v["height"] == 1080 and v["r_frame_rate"] == "24/1"
    assert a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2
    assert a["tags"]["language"] == "por"
    assert int(v["nb_frames"]) == DADOS["total"] and float(v["start_time"]) == 0.0
    assert abs(float(v["duration"]) - length) < 0.001 and abs(float(a["duration"]) - length) < 0.024
    assert len(d["chapters"]) == len(CAP)
    for ch, (n, cap) in zip(d["chapters"], CAP.items()):
        assert abs(float(ch["start_time"]) - cap[0]["inicio"] / FPS) < 0.0011
        assert abs(float(ch["end_time"]) - cap[-1]["fim"] / FPS) < 0.0011
        assert ch["tags"]["title"] == cap[0]["titulo"]
    ss = [track for track in d["streams"] if track["codec_type"] == "subtitle"]
    assert len(ss) == int(not cc)
    if not cc:
        assert ss[0]["codec_name"] == "mov_text" and ss[0]["tags"]["language"] == "por"
        extraida = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:s:0", "-f", "srt", "-"], text=True
        )
        original = subs(SRT.read_text())
        copia = subs(extraida)
        assert len(original) == len(copia) == sum(len(s["frases"]) for s in DADOS["planos"])
        roteiro = [t for s in DADOS["planos"] for t in s["frases"]]
        assert [" ".join(t.split()) for _, _, t in original] == [" ".join(t.split()) for t in roteiro]
        for (x, y, s), (z, w, l) in zip(original, copia):
            assert s == l and abs(x - z) <= 1 and abs(y - w) <= 1, (s, l, x, z, y, w)
    pts = np.fromstring(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts",
                "-of",
                "csv=p=0",
                str(path),
            ],
            text=True,
        ),
        sep="\n",
    )
    assert len(pts) == DADOS["total"] and np.all(np.diff(np.sort(pts)) == 1000)
    z = dict(
        arquivo=path.name,
        bytes=path.stat().st_size,
        sha256=hash_arquivo(path),
        duracao_s=length,
        quadros=int(v["nb_frames"]),
        capitulos=len(d["chapters"]),
        legenda="fixa" if cc else "selecionável",
    )
    print(z, flush=True)
    return z


def compara_quadros():
    """Decodifica ambos os arquivos e confere a presença do texto na faixa inferior."""
    intervalos = subs(SRT.read_text())
    tempos = np.arange(DADOS["total"]) * 1000 / FPS
    esperado = np.zeros(len(tempos), dtype=bool)
    for ini, fim, _ in intervalos:
        esperado |= (tempos >= ini) & (tempos < fim)
    processos = []
    obtido = np.zeros_like(esperado)
    try:
        for fixa in (False, True):
            # O áudio também é decodificado. Somente as linhas da legenda são lidas pelo Python.
            args = [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-threads",
                "4",
                "-filter_threads",
                "1",
                "-i",
                str(nome(fixa)),
                "-map",
                "0:v:0",
                "-vf",
                "scale=480:270:flags=bilinear,format=rgb24,crop=480:31:0:225",
                "-f",
                "rawvideo",
                "pipe:1",
                "-map",
                "0:a:0",
                "-f",
                "null",
                os.devnull,
            ]
            processos.append(subprocess.Popen(args, stdout=subprocess.PIPE))

        def verde(processo):
            buf = processo.stdout.read(480 * 31 * 3)
            assert len(buf) == 480 * 31 * 3, "Fim inesperado do vídeo"
            return np.frombuffer(buf, dtype=np.uint8)[1::3].astype(np.int16)

        for i in range(len(tempos)):
            delta = np.abs(verde(processos[0]) - verde(processos[1]))
            # Diferenças pequenas são esperadas devido às duas codificações H.264.
            obtido[i] = np.count_nonzero(delta > 75) > 10
        for processo in processos:
            assert not processo.stdout.read(1), "Vídeo com quadros excedentes"
            assert processo.wait() == 0
    finally:
        for processo in processos:
            if processo.poll() is None:
                processo.kill()
                processo.wait()
            processo.stdout.close()
    erros = np.flatnonzero(esperado != obtido)
    assert not len(erros), ("Legenda fixa fora de tempo", len(erros), erros[:16])
    print(f"Legenda fixa presente em {obtido.sum()} dos {len(tempos)} quadros, conforme o SRT.", flush=True)
    return int(obtido.sum())


def main():
    if "--verificar" not in sys.argv:
        som = audio()
        for cc in [False, True]:
            exporta(som, cc)
    completo = "--rapido" not in sys.argv
    items = [verifica(cc) for cc in [False, True]]
    if completo:
        nleg = compara_quadros()
        lu, pk = nivel(nome(False))
        print("AAC •", lu, "LUFS •", pk, "dBTP", flush=True)
        assert abs(lu + 16) < 0.6 and pk <= -1.0
        (WORK / "controle.json").write_text(
            json.dumps(
                dict(arquivos=items, quadros_com_legenda=nleg, LUFS=lu, dBTP=pk), indent=2, ensure_ascii=False
            )
        )


if __name__ == "__main__":
    main()
