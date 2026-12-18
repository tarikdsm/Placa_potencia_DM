"""O roteiro é a chave das falas, das tomadas e das legendas traduzidas."""

import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
WORK = ROOT / ".local/documentario"
OUT = ROOT / "resultados/UDR_20min"
ANIMA = ROOT / "revisao09/filme"
LANG = ("pt-BR", "en", "es", "zh-Hans", "ko")
FPS = 24
DUR = 1200
SR = 24000
WORK.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True, parents=True)


def pares(s):
    return [a.strip() for a in s.split("|")]


def extenso(s, lang):
    """Nos textos para a voz, expande as marcações recorrentes."""
    abbr = {
        "UniFi Dream Router": ("iúni fái drim ráuter", "You nee fye Dream Router"),
        "Dream Router": ("drim ráuter", "Dream Router"),
        "MOSFETs": ("mós féts", "moss fets"),
        "MOSFET": ("mós féti", "moss fet"),
        "flyback": ("flái béqui", "fly back"),
        "PoE": ("pê ó é", "P O E"),
        "LM5121": ("éle ême cinquenta e um, vinte e um", "L M fifty one, twenty one"),
        "T1": ("tê um", "tee one"),
        "U4": ("u quatro", "you four"),
        "U7": ("u sete", "you seven"),
        "U8": ("u oito", "you eight"),
        "U9": ("u nove", "you nine"),
        "D6": ("dê seis", "dee six"),
        "D11": ("dê onze", "dee eleven"),
        "L7": ("éle sete", "ell seven"),
        "XQ1": ("xis quê um", "ex cue one"),
        "LEDs": ("lédis", "L E Dees"),
        "T": ("tê", "tee"),
        "LED": ("lédi", "L E D"),
        "22 V": ("vinte e dois vólts", "twenty two volts"),
        "54 V": ("cinquenta e quatro vólts", "fifty four volts"),
        "127 V": ("cento e vinte e sete vólts", "one hundred and twenty seven volts"),
        "230 V": ("duzentos e trinta vólts", "two hundred and thirty volts"),
        "100 V": ("cem vólts", "a hundred volts"),
        "700 V": ("setecentos vólts", "seven hundred volts"),
        "X2": ("xis dois", "ex two"),
        "Semitel": ("Semitél", "Semi tell"),
    }
    s = re.sub(r"\[([^\]~]+)~([^\]]+)\]", r"\2", s)
    for key, (pt, en) in abbr.items():
        s = re.sub(
            r"(?<!\w)" + re.escape(key) + r"(?!\w)", pt if lang == "pt-BR" else en, s
        )
    assert not re.search(r"[0-9\[\]~Ωµ]", s), s
    return s


def script():
    shots = []
    ch = n = 0
    for raw in (BASE / "roteiro.txt").read_text().splitlines():
        if not raw.strip() or raw.startswith("//"):
            continue
        if raw.startswith("#"):
            ch += 1
            n = 0
            titles = dict(zip(LANG, pares(raw[1:]), strict=True))
            continue
        name, pt, en = raw.split("\t")
        n += 1
        speech, sub = {}, {}
        for lg, words in zip(LANG[:2], (pt, en)):
            speech[lg] = [extenso(x, lg) for x in pares(words)]
            sub[lg] = [
                re.sub(r"\[([^\]~]+)~([^\]]+)\]", r"\1", x) for x in pares(words)
            ]
            assert len(sub[lg]) == 2 and all(sub[lg]), name
        shots.append(
            {
                "key": name,
                "ch": ch,
                "n": n,
                "title": titles,
                "sub": sub,
                "speech": speech,
            }
        )
    assert len({x["key"] for x in shots}) == len(shots)
    return shots


def translations(shots):
    lines = [
        raw
        for raw in (BASE / "traducoes.txt").read_text().splitlines()
        if raw and not raw.startswith("#")
    ]
    for raw, shot in zip(lines, shots, strict=True):
        key, *cols = raw.split("\t")
        assert key == shot["key"], (key, shot["key"])
        for lang, txt in zip(LANG[2:], cols, strict=True):
            unit = pares(txt)
            assert len(unit) == 2 and all(unit), key
            shot["sub"][lang] = unit
    return shots


if __name__ == "__main__":
    s = script()
    for c in range(1, s[-1]["ch"] + 1):
        a = [x for x in s if x["ch"] == c]
        print(
            c,
            a[0]["title"]["pt-BR"],
            len(a),
            *(sum(len(" ".join(q["speech"][l]).split()) for q in a) for l in LANG[:2]),
        )
    print(
        "TOTAL",
        len(s),
        *(sum(len(" ".join(q["speech"][l]).split()) for q in s) for l in LANG[:2]),
    )
