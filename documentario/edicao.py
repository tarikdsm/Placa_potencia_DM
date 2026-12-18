"""Cronometragem da montagem, locuções e legendas a partir das falas sintetizadas."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import unicodedata

import numpy as np
import soundfile as sf
from locucao import arquivos, grava
from scipy import signal
from texto import BASE, DUR, FPS, LANG, SR, WORK, script, translations


def escolher(shot, compute=False):
    vozes = LANG[:2]
    ref = [grava(shot, l, 1.0, False) for l in vozes]
    dt = np.diff([x["samples"] / SR for x in ref])[0]
    rates = [1.0, 1.0]
    # O inglês tem em média mais sílabas faladas neste elenco. Evita
    # silêncios longos na outra dublagem sem alterar a altura da voz.
    if abs(dt) > 0.72:
        rates[int(dt > 0)] = 1.048 if abs(dt) < 1.45 else 1.07
    if abs(dt) > 1.08:
        rates[int(dt < 0)] = 0.954 if abs(dt) < 1.50 else 0.925
    result = {}
    for i, (lg, rate) in enumerate(zip(vozes, rates)):
        try:
            d = grava(shot, lg, rate, compute)
        except FileNotFoundError:
            if not compute:
                raise
        if rate != 1.0 and abs(d["samples"] - ref[1 - i]["samples"]) > abs(dt) * SR:
            rate = 1.0
            d = ref[i]
        result[lg] = {"rate": rate, **d}
    return result


def schedule(shots, compute):
    lengths = []
    for i, s in enumerate(shots):
        s["take"] = takes = escolher(s, compute)
        maxsec = max(t["samples"] for t in takes.values()) / SR
        end = i == len(shots) - 1 or s["ch"] != shots[i + 1]["ch"]
        # O último plano tem respiro para a tela final e a cauda musical.
        s["pre"] = 0.41 if s["n"] == 1 else 0.08
        s["post"] = (
            0.57
            if end
            else (
                0.34
                if s["key"]
                not in (
                    "enigma",
                    "gancho",
                    "pergunta",
                    "minimo",
                    "aberta",
                    "volta",
                    "desafio",
                )
                else 0.62
            )
        )
        if i == len(shots) - 1:
            s["post"] = 4.35
        lengths.append(maxsec)
    maxdur = sum(lengths)
    spaces = sum(s["pre"] + s["post"] for s in shots)
    factor = (DUR - spaces) / maxdur
    print(
        f"Falas mais longas {maxdur:.3f} s, pausas {spaces:.3f} s, ajuste {factor:.4f}",
        flush=True,
    )
    assert 0.93 < factor < 1.1
    frames = 0.0
    for s, sec in zip(shots, lengths):
        s["a"] = round(frames)
        frames += (s["pre"] + sec * factor + s["post"]) * FPS
        s["b"] = round(frames)
        for take in s["take"].values():
            natural = take["samples"] / SR
            avail = (s["b"] - s["a"]) / FPS - s["pre"] - s["post"]
            # Pequenas variações cabem nas pausas. Encurtamentos maiores
            # empregam WSOLA preservando frequência e duração das consoantes.
            rate = max(1.0, natural / (avail + 0.075))
            if rate > 1:
                rate *= 1.004
            take.update(
                tempo=round(rate, 6), offset=s["pre"] + 0.27 * max(0, avail - natural)
            )
    assert shots[-1]["b"] == DUR * FPS
    return shots


def som(take, shot, lang):
    path, _ = arquivos(shot, lang, take["rate"])
    x, sr = sf.read(path, dtype="float32")
    assert sr == SR and len(x) == take["samples"]
    if take["tempo"] > 1.0001:
        cmd = [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(SR),
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            f"atempo={take['tempo']:.6f}",
            "-f",
            "f32le",
            "-",
        ]
        raw = subprocess.check_output(cmd, input=np.pad(x, (0, 1200)).tobytes())
        x = np.frombuffer(raw, dtype="<f4")[: round(len(x) / take["tempo"])].copy()
    a = signal.sosfilt(signal.butter(2, 66, fs=SR, btype="highpass", output="sos"), x)
    # Estima nível pelo trecho ativo da voz. Compressão suave só nos picos.
    q = signal.sosfilt(signal.butter(1, 1300, fs=SR, btype="highpass", output="sos"), a)
    w = a + q * 0.14
    level = np.sqrt(np.mean(w[w * w > 0.000020] ** 2))
    w = w * 0.136 / max(0.002, level)
    w = w / np.power(1 + (np.abs(w) / 0.89) ** 6, 1 / 6)
    w[:100] *= np.linspace(0, 1, 100)
    w[-200:] *= np.linspace(1, 0, 200)
    return w.astype("f4")


def assemble(shots):
    preview = []
    for lg in LANG[:2]:
        voice = np.zeros(SR * DUR, "f4")
        last = 0
        for s in shots:
            take = s["take"][lg]
            x = som(take, s, lg)
            a = round(SR * (s["a"] / FPS + take["offset"]))
            assert a >= last
            last = b = a + len(x)
            assert b < round(SR * s["b"] / FPS), (s["key"], b)
            voice[a:b] = x
            cut = a + round(take["cut"] / take["tempo"])
            take["times"] = [round(i / SR, 5) for i in (a, cut, b)]
        sf.write(WORK / f"voz.{lg}.flac", voice, SR, subtype="PCM_24")
    for s in shots:
        slim = {k: s[k] for k in ("key", "ch", "n", "a", "b")}
        slim["voz"] = {l: s["take"][l]["times"] for l in LANG[:2]}
        slim["corte"] = round(np.mean([v[1] for v in slim["voz"].values()]) * FPS)
        preview.append(slim)
    (BASE / "montagem.json").write_text(
        json.dumps(
            {"fps": FPS, "total": FPS * DUR, "planos": preview},
            ensure_ascii=False,
            indent=1,
        )
        + "\n"
    )
    return preview


def stamp(ms):
    s, rest = divmod(int(ms), 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{rest:03d}"


WEAK = {
    "pt-BR": "a o de em com um por do e da pela as dos uma ou pelo na ao no os para mas que entre se pelos das",
    "en": "a an the by in for on its out or of off from to that this these and at as if with their our your",
    "es": "a la el con un por los una y al o para las su si en del que de entre",
    "ko": "",
    "zh-Hans": "",
}

TITULO = {
    "pt-BR": "A fonte do UniFi Dream Router",
    "en": "Inside the UniFi Dream Router power supply",
    "es": "Por dentro de la fuente de alimentación del UniFi Dream Router",
    "zh-Hans": "UniFi Dream Router 电源的内部结构与工作原理",
    "ko": "UniFi Dream Router 전원 공급 장치의 구조와 작동 원리",
}


def width(txt):
    return sum(
        1 if unicodedata.east_asian_width(x) not in ("W", "F") else 2 for x in txt
    )


def split(txt, lang):
    txt = txt.strip()
    if width(txt) <= 40:
        return txt
    scores = []
    for i in range(1, len(txt)):
        if lang != "zh-Hans" and txt[i] != " ":
            continue
        x, y = txt[:i].strip(), txt[i:].strip()
        if not x or not y or max(width(x), width(y)) > 42:
            continue
        if lang == "zh-Hans" and (
            y[0] in "。，？、！：）"
            or x[-1] in "（「"
            or (x[-1].isascii() and y[0].isascii())
        ):
            continue
        if x[-1].isdigit() and re.match(
            r"(?:m?[AVWΩ]|µ[HF]|mm|Hz|%|kHz|ns|伏|赫兹|微亨|毫)", y
        ):
            continue
        pair = x.split()[-1] + " " + y.split()[0]
        cost = abs(width(x) - width(y)) * 0.62
        if x[-1] in ",.?。！，？!":
            cost -= 11
        if x.split()[-1].lower() in WEAK[lang].split():
            cost += 9
        if y.split()[0] in (
            "que",
            "and",
            "ou",
            "or",
            "mas",
            "e",
            "y",
            "para",
            "when",
            "while",
            "but",
            "ainda",
            "com",
            "con",
            "de",
            "sobre",
            "to",
        ):
            cost -= 3
        if pair in (
            "Dream Router",
            "UniFi Dream",
            "Dream Router.",
            "a hundred",
            "vinte e",
            "por cento",
            "common mode",
            "output voltage",
            "corrente alternada.",
        ):
            cost += 18
        scores.append((cost, x + "\n" + y))
    if not scores:
        raise ValueError((lang, txt))
    return min(scores)[1]


def export_subs(pts, shots):
    reports = {}
    for lg in LANG:
        seq = []
        md = []
        report = []
        for s, plan in zip(shots, pts, strict=True):
            assert s["key"] == plan["key"]
            if s["n"] == 1:
                md.append(
                    f"## {stamp(round(plan['a'] / FPS * 1000))[3:8]} · {s['title'][lg]}\n"
                )
            txt = s["sub"][lg]
            md.append((" " if lg != "zh-Hans" else "").join(txt) + "\n")
            vp = plan["voz"]
            times = np.array(list(vp.values()))
            st, ct, en = (
                vp[lg]
                if lg in vp
                else [times[:, 0].min(), times[:, 1].mean(), times[:, 2].max()]
            )
            a = max(round(plan["a"] / FPS * 1000), round(st * 1000) - 90)
            maxend = round(plan["b"] / FPS * 1000) - 35
            z = min(maxend, round(en * 1000) + 400)
            lengths = np.array([width(x) for x in txt])
            target = a + (z - a) * lengths[0] / sum(lengths)
            mid = round(ct * 1000) - 48
            delta = 190 if lg in vp else 550
            limit = 21 if lg in vp else 19
            # Tolera poucos quadros ao redor do primeiro fonema. Com uma
            # tradução longa, reparte melhor o tempo de leitura disponível.
            ideal = np.clip(target, mid - delta, mid + delta)
            mid = round(
                np.clip(
                    np.clip(
                        mid,
                        a + max(1030, lengths[0] * 1000 / limit + 36),
                        z - max(1030, lengths[1] * 1000 / limit),
                    ),
                    min(mid, ideal),
                    max(mid, ideal),
                )
            )
            mid = int(np.clip(mid, a + 1010, z - 975))
            for p, q, sub in ((a, mid - 34, txt[0]), (mid, z, txt[1])):
                body = split(sub, lg)
                assert q > p and q - p < 7800
                report.append(
                    (round(1000 * len(sub) / (q - p), 2), s["key"], q - p, sub)
                )
                seq.append(f"{len(seq) + 1}\n{stamp(p)} --> {stamp(q)}\n{body}\n")
        report.sort(reverse=True)
        reports[lg] = report
        print(lg, len(seq), "legendas", report[:3], "mínimo", min(x[2] for x in report))
        (BASE / "legendas" / f"UDR.{lg}.srt").write_text("\n".join(seq))
        (BASE / f"transcricao.{lg}.md").write_text(
            f"# {TITULO[lg]}\n\n" + "\n".join(md)
        )
    (WORK / "ritmo.json").write_text(json.dumps(reports, ensure_ascii=False, indent=1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sintetizar", action="store_true")
    p.add_argument("--legendas", action="store_true")
    args = p.parse_args()
    shots = translations(script())
    if not args.legendas:
        pts = assemble(schedule(shots, args.sintetizar))
    else:
        pts = json.loads((BASE / "montagem.json").read_text())["planos"]
    export_subs(pts, shots)


if __name__ == "__main__":
    main()
