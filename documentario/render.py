"""Renderização bilíngue e revisão dos grafismos. Não chama serviços de publicação."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from importlib import import_module

from cinema import Plano, elenco
from palco import Estudio
from PIL import Image, ImageDraw
from texto import FPS, LANG, WORK

TMP = WORK / "video"
TEST = WORK / "previas"
TMP.mkdir(exist_ok=True)
TEST.mkdir(exist_ok=True)


def dirigir(engine, s, frame, lg, cache=None):
    f = Plano(engine, s, frame, lg, cache)
    mod = import_module(
        ("abertura", "construcao", "primario_doc", "controle_doc", "fecho")[
            next(i for i, limit in enumerate((2, 4, 8, 12, 16)) if s["ch"] <= limit)
        ]
    )
    getattr(mod, "cap" + str(s["ch"]))(f)
    return f.end(), f


def inspecionar(f):
    boxes = f.tela.boxes
    problemas = f.tela.issues.copy()
    for i, (txt, x, y, xx, yy, sz, a) in enumerate(boxes):
        if a < 0.39 or not txt:
            continue
        if x < 37 or xx > 1883 or y < 23 or yy > 893:
            problemas.append(("margem", txt, round(x), round(y), round(xx), round(yy)))
        if sz < 20:
            problemas.append(("letra", txt, round(sz)))
        for word, l, t, r, b, size, alpha in boxes[:i]:
            if alpha < 0.4 or txt == word:
                continue
            area = max(0, min(xx, r) - max(x, l)) * max(0, min(yy, b) - max(y, t))
            if area > max(0.094 * min((r - l) * (b - t), (xx - x) * (yy - y)), 17):
                problemas.append(("texto", txt, word))
    return problemas


def previa(g, shots, lg, fracs, grade):
    allnotes = []
    thumbs = []
    for s in shots:
        for pct in fracs:
            frame = min(s["b"] - 1, round(s["a"] + (s["b"] - s["a"]) * pct))
            arr, f = dirigir(g, s, frame, lg)
            notes = inspecionar(f)
            if notes:
                print(s["key"], pct, lg, notes, flush=True)
                allnotes.append([s["key"], pct, lg, notes])
            im = Image.fromarray(arr).convert("RGB")
            path = (
                TEST / f"{f.ch:02d}_{f.n:02d}_{f.key}_{lg}_{round(pct * 100):02d}.jpg"
            )
            im.save(path, quality=96, subsampling=0)
            if grade:
                thumbs.append((f.key, im.resize((448, 252), Image.Resampling.LANCZOS)))
    if grade:
        w = 3
        h = (len(thumbs) + w - 1) // w
        sheet = Image.new("RGB", (w * 448, h * 275), (5, 12, 22))
        d = ImageDraw.Draw(sheet)
        for i, (label, img) in enumerate(thumbs):
            x, y = i % w * 448, i // w * 275
            sheet.paste(img, (x, y))
            d.text((x + 8, y + 255), label, fill="#acdada")
        sheet.save(TEST / f"{grade}_{lg}.jpg", quality=94)
    print(len(shots) * len(fracs), "amostras", lg, len(allnotes), "avisos", flush=True)


def encoder(file, width, q, profile):
    return subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-video_size",
            f"{width}x{width * 9 // 16}",
            "-framerate",
            str(FPS),
            "-i",
            "pipe:0",
            "-filter_threads",
            "2",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1",
            "-map_metadata",
            "-1",
            "-an",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "5.0",
            "-threads",
            "6",
            "-preset",
            profile,
            "-crf",
            str(q),
            "-bf",
            "2",
            "-flags",
            "+cgop",
            "-g",
            "48",
            "-keyint_min",
            "12",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
            "-video_track_timescale",
            "24000",
            str(file),
        ],
        stdin=subprocess.PIPE,
        bufsize=-1,
    )


def movie(g, ch, shots, langs, quality, profile, force):
    tasks = []
    for lg in langs:
        final = TMP / f"{ch:02d}.{lg}.mp4"
        temp = final.with_suffix(".em-producao.mp4")
        if final.exists() and not force:
            print("Preservado", final, flush=True)
        else:
            tasks.append((lg, encoder(temp, g.w, quality, profile), temp, final))
    if not tasks:
        return
    start = time.perf_counter()
    count = 0
    total = shots[-1]["b"] - shots[0]["a"]
    warnings = []
    notified = set()
    print("Início do capítulo", ch, total, "quadros", flush=True)
    try:
        for s in shots:
            for i in range(s["a"], s["b"]):
                cache = {} if len(tasks) > 1 else None
                for lg, proc, temp, final in tasks:
                    frame, f = dirigir(g, s, i, lg, cache)
                    proc.stdin.write(frame.data)
                    for note in inspecionar(f):
                        key = (lg, f.k, note[0], note[1])
                        if key in notified:
                            continue
                        notified.add(key)
                        warnings.append((lg, f.k, f.frame, note))
                        print("REVER", lg, f.k, f.frame, note, flush=True)
                count += 1
            elapsed = time.perf_counter() - start
            print(
                f"{ch:02d} {s['key']:<15} {count:4}/{total:4} {elapsed:.1f}s {count / elapsed:.2f} fps",
                flush=True,
            )
    finally:
        for _, proc, _, _ in tasks:
            proc.stdin.close()
        for _, proc, _, _ in tasks:
            assert proc.wait() == 0
    for lg, proc, temp, final in tasks:
        n = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_entries",
                "stream=nb_frames",
                "-of",
                "csv=p=0",
                str(temp),
            ]
        )
        assert int(n) == total
        os.replace(temp, final)
        print("Salvo", final.name, final.stat().st_size, "bytes", flush=True)
    (TMP / f"{ch:02d}.json").write_text(
        json.dumps(warnings, ensure_ascii=False, indent=1)
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("partes", nargs="*")
    p.add_argument("--teste", action="store_true")
    p.add_argument("--tempos", default=".62")
    p.add_argument("--grade")
    p.add_argument("--largura", type=int)
    p.add_argument("--aa", type=int, default=4)
    p.add_argument("--perfil", default="medium")
    p.add_argument("--crf", type=float, default=15.7)
    p.add_argument("--forcar", action="store_true")
    p.add_argument("--idioma", choices=LANG[:2])
    arg = p.parse_args()
    w = arg.largura or (960 if arg.teste else 2560)
    args = [x.lstrip("0") for x in arg.partes]
    shots = [
        s for s in elenco() if not args or str(s["ch"]) in args or s["key"] in args
    ]
    assert shots, "nenhum plano escolhido"
    g = Estudio(w, arg.aa)
    langs = [arg.idioma] if arg.idioma else LANG[:2]
    if arg.teste:
        for lg in langs:
            previa(g, shots, lg, list(map(float, arg.tempos.split(","))), arg.grade)
    else:
        assert w == 2560 and all(x.isdigit() for x in args)
        for ch in sorted({s["ch"] for s in shots}):
            movie(
                g,
                ch,
                [s for s in shots if s["ch"] == ch],
                langs,
                arg.crf,
                arg.perfil,
                arg.forcar,
            )


if __name__ == "__main__":
    main()
