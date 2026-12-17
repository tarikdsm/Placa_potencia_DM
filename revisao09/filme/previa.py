"""Prévia de 45 segundos, com abertura do transformador e fecho próprios."""

import argparse
import json
import subprocess

import numpy as np
import soundfile as sf
from arte import GRAY, NAVY, WHITE, Tela, ease
from grafia import TAGS
from motor import AQUA, BASE, GOLD, ORANGE, T1, WORK, Filme3D, smooth
from planos import CAPS, FPS, LEG, legenda
from primario import separar
from render import codifica, diretor
from trilha import FAIXA, MIX, nivel

PASTA = WORK / "previa"
SAIDA = BASE.parents[1] / "resultados/Previa_45s.mp4"
FIM = 45 * FPS
FECHO = 1004
TAXA = 48000


def quadro(g, i):
    if not (829 <= i < 889 or i >= FECHO):
        return diretor(g, i, True)[0]
    g.reset()
    t = i / FPS
    if i < FECHO:
        u = (i - 829) / 60
        q = smooth(u / 0.72)
        g.only("T1")
        g.hide(TAGS)
        separar(g, u)
        g.cam(
            (T1[0], T1[1], 8.3 + 10 * q),
            79 + 105 * q,
            -36 + 76 * ease(u),
            36 - 21 * q,
            0.675,
            0.464,
            10 - 18 * u,
            62,
            0.022,
        )
        g.glow("T1/N2", AQUA, 0.75 * q)
        g.lum = 1.21
        ar = g.render(t)
        p = Tela(ar)
        p.dark("l", 1.0, 0.45)
        a = smooth(u / 0.25)
        p.cap("MODELO 3D", 93, 304, 484, AQUA, a, 39)
        p.txt("ATQ27", 85, 515, 150, WHITE, a, 800)
        p.txt("Por camadas", 92, 611, 66, GOLD, a, 700)
        p.grad(0, 820, 1920, 260, [(0, NAVY, 0), (1, NAVY, 0.72)], True)
        legenda(p, t)
    else:
        u = (i - FECHO) / (FIM - FECHO)
        q = ease(u)
        g.only("T1")
        g.hide(TAGS)
        g.bobinas()
        g.hide("T1/isolamento T1/folha T1/carretel")
        for tag, dz in [
            ("faixa", 20),
            ("ferrite_superior", 13),
            ("base", -7),
            ("ferrite_inferior", -6),
            ("N4", 4.5),
        ]:
            g.move("T1/" + tag, (0.0, 0.0, dz * (0.65 + 0.35 * q)))
        g.glow("T1/N2", AQUA, 0.87).glow("T1/N3", ORANGE, 0.72)
        g.cam((T1[0], T1[1], 16.2), 91 + 11 * q, -64 + 40 * q + 5 * u, 14, 0.74, 0.49, -15, 74, 0.009)
        g.lum = 1.21
        ar = g.render(t)
        p = Tela(ar)
        p.dark("l", 1.0, 0.6)
        a = ease(u / 0.19)
        p.cap("UNIFI DREAM ROUTER", 102, 222, 736, AQUA, a, 42)
        p.txt("Por dentro", 86, 434 + 48 * (1 - a), 152, WHITE, a, 800, maxw=823, shadow=True)
        p.txt("da fonte", 82, 628 + 48 * (1 - a), 194, GOLD, a, 800, maxw=807, shadow=True)
        b = ease((u - 0.12) / 0.24)
        p.line(102, 734, 102 + 313 * b, 734, WHITE, 5, b)
        p.txt("Filme completo   •   14 min 57 s", 98, 852, 47, WHITE, b, 700, maxw=850)
        p.txt("Estudo virtual   /   13 capítulos", 101, 928, 34, GRAY, b, "mono", maxw=850)
        p.ret(0, 0, 1920, 1080, NAVY, smooth((u - 0.88) / 0.11))
    p.finish()
    return ar


def som():
    """Preservar as oito primeiras falas. O fecho musical não inclui a nona."""
    n = FIM * TAXA // FPS
    m = FECHO * TAXA // FPS
    falado, sr = sf.read(MIX, stop=m, dtype="float64")
    musica, sr2 = sf.read(FAIXA, stop=n // 2, dtype="float64")
    assert sr == TAXA and sr2 * 2 == sr and falado.shape == (m, 2)
    from scipy.signal import resample_poly

    musica = resample_poly(musica, 2, 1, axis=0)
    trans = int(0.22 * TAXA)
    a = np.linspace(0.0, 1.0, trans)[:, None]
    mix = musica * 0.91
    mix[: m - trans] = falado[:-trans]
    mix[m - trans : m] = falado[-trans:] * (1 - a) + mix[m - trans : m] * a
    # Acorde curto na entrada do título, composto para a prévia.
    tt = np.arange(n - m)[:, None] / TAXA
    for k, (f, amp) in enumerate(
        [(110, 0.10), (220, 0.066), (329.628, 0.046), (493.883, 0.039), (659.255, 0.026)]
    ):
        u = np.maximum(0, tt - k * 0.049)
        h = np.sin(2 * np.pi * u * f) * amp * (1.0 - np.exp(-85 * u)) * np.exp(-1.5 * u)
        mix[m:] += h * ([0.82, 1.0] if k % 2 else [1.0, 0.82])
    fade = int(1.26 * TAXA)
    mix[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    out = PASTA / "previa.wav"
    sf.write(out, mix, TAXA, subtype="FLOAT")
    return out


def gerar():
    PASTA.mkdir(exist_ok=True, parents=True)
    SAIDA.parent.mkdir(exist_ok=True)
    assert CAPS[1][7]["fim"] == 1006 and LEG[15][1] < FECHO / FPS < LEG[16][0]
    g = Filme3D(1280, 720, 4, 2048)
    cod = codifica(PASTA / "corte.mp4", 1280, 720, 14.5, "veryfast")
    try:
        for i in range(FIM):
            cod.stdin.write(quadro(g, i).data)
            if i % 180 == 179:
                print(i + 1, "/", FIM, flush=True)
    finally:
        cod.stdin.close()
    if cod.wait():
        raise RuntimeError("Erro na composição da prévia")


def finalizar():
    wav = som()
    db, pk = nivel(wav)
    audio = f"volume={min(-16 - db, -1.7 - pk):.3f}dB"
    tmp = PASTA / "pronta.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            str(PASTA / "corte.mp4"),
            "-i",
            str(wav),
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "slow",
            "-threads",
            "5",
            "-maxrate",
            "1450k",
            "-bufsize",
            "2450k",
            "-pix_fmt",
            "yuv420p",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-af",
            audio,
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Por dentro da fonte do UniFi Dream Router | Prévia de 45 segundos",
            "-metadata:s:a:0",
            "language=por",
            str(tmp),
        ],
        check=True,
    )
    info = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", str(tmp)])
    )
    v, a = info["streams"]
    assert (v["r_frame_rate"], v["width"], v["height"], int(v["nb_frames"])) == ("24/1", 1280, 720, FIM)
    assert a["channels"] == 2 and a["sample_rate"] == "48000"
    assert all(abs(float(x["duration"]) - 45) < 0.002 for x in (v, a))
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(tmp), "-f", "null", "-"], check=True)
    lu, pico = nivel(tmp)
    print("Prévia", tmp.stat().st_size, "bytes", lu, "LUFS", pico, "dBTP")
    if abs(lu + 16) > 1.0 or pico > -0.9:
        raise ValueError("Rever o nível da trilha curta.")
    tmp.replace(SAIDA)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--remontar", action="store_true", help="Reutiliza o corte já renderizado.")
    args = cli.parse_args()
    if not args.remontar:
        gerar()
    finalizar()
