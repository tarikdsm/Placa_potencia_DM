"""Síntese local com fonemas cronometrados, sem conexão externa."""

import argparse
import hashlib
import json
import sys
from functools import lru_cache

import numpy as np
import soundfile as sf
from texto import ANIMA, LANG, SR, WORK, script

sys.path.insert(0, str(ANIMA))
from voz import load

SPEAKER = {"pt-BR": ("pm_alex", "pt-br", 1.00), "en": ("am_michael", "en-us", 1.025)}
CACHE = WORK / "vozes"
CACHE.mkdir(exist_ok=True)
sintetizador = lru_cache(1)(load)


def arquivos(shot, lg, rate):
    words = shot["speech"][lg]
    key = hashlib.sha256(
        json.dumps([words, SPEAKER[lg], round(rate, 4), "doc.2"]).encode()
    ).hexdigest()[:16]
    wav = CACHE / (key + ".wav")
    return wav, wav.with_suffix(".json")


def grava(shot, lg, rate=1.0, compute=True):
    path, meta = arquivos(shot, lg, rate)
    speaker, language, base = SPEAKER[lg]
    if not (path.exists() and meta.exists()):
        if not compute:
            raise FileNotFoundError(f"{shot['key']} {lg} {rate}")
        k = sintetizador()
        words = shot["speech"][lg]
        ph = [" ".join(k.tokenizer.phonemize(x, language).split()) for x in words]
        merged = " ".join(ph)
        ix = len(k.tokenizer.known(ph[0] + " "))
        s, sr, t = k.create_timed(
            merged,
            speaker,
            speed=base * rate,
            lang=language,
            is_phonemes=True,
            trim=False,
            sentence_pause=0.235,
            clause_pause=0.068,
        )
        assert len(k.tokenizer.known(merged)) == len(t) and sr == SR
        assert len(s) > SR and np.isfinite(s).all()
        loud = np.flatnonzero(abs(s) > max(0.0012, 0.0035 * abs(s).max()))
        a = max(0, loud[0] - int(0.061 * sr))
        b = min(len(s), loud[-1] + int(0.099 * sr))
        s = s[a:b].copy()
        s[:140] *= np.linspace(0, 1, 140)
        s[-320:] *= np.linspace(1, 0, 320)
        cut = int(round(t[ix].start * sr) - a)
        data = {
            "samples": len(s),
            "cut": cut,
            "phones": ph,
            "txt": words,
            "speed": round(base * rate, 5),
        }
        assert sr * 0.35 < cut < len(s) - sr * 0.35, (shot["key"], cut)
        sf.write(path, s, sr, subtype="FLOAT")
        meta.write_text(json.dumps(data, ensure_ascii=False))
        print(
            f"{lg} {shot['key']:14} {len(s) / sr:5.2f} s  {cut / sr:4.2f}  {base * rate:5.3f}  {' '.join(words)}",
            flush=True,
        )
    return json.loads(meta.read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=LANG[:2])
    parser.add_argument("--rate", type=float, default=1.0)
    parser.add_argument("--shots", nargs="*")
    opt = parser.parse_args()
    acc = 0.0
    for shot in script():
        if not opt.shots or shot["key"] in opt.shots:
            acc += grava(shot, opt.lang, opt.rate)["samples"] / SR
    print(f"Tempo de voz {opt.lang} {acc:.2f} s")
