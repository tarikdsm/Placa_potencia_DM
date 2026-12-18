"""Cópia sem recodificação das faixas de áudio e vídeo prontas para o Studio e o VLC."""

import hashlib
import json
import shutil
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

from base import AQUI, AUDIO, LANG, OUT, TMP

CODES = {"pt-BR": "por", "en": "eng", "es": "spa", "zh-Hans": "zho", "ko": "kor"}
NAMES = {
    "pt-BR": "Português (Brasil)",
    "en": "English",
    "es": "Español",
    "zh-Hans": "简体中文",
    "ko": "한국어",
}
YT = OUT / "UDR_Noite_YouTube.mp4"
MULTI = OUT / "UDR_Noite_Multilingue.mp4"
KIT = OUT / "UDR_Noite_Kit.zip"
MANIFEST = OUT / "SHA256SUMS.txt"


def empacotar(destino, multi=False):
    sons = AUDIO if multi else ["en"]
    subs = LANG if multi else []
    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error", "-i", TMP / "imagem.mp4"]
    for lang in sons:
        cmd += ["-i", OUT / f"UDR_Noite_{lang}.m4a"]
    for lang in subs:
        cmd += ["-i", OUT / f"UDR_Noite.{lang}.srt"]
    cmd += ["-map", "0:v:0"]
    for i, _ in enumerate(sons, 1):
        cmd += ["-map", f"{i}:a:0"]
    for i, _ in enumerate(subs, len(sons) + 1):
        cmd += ["-map", f"{i}:s:0"]
    cmd += [
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-c:v",
        "copy",
        "-c:a",
        "copy",
    ]
    if subs:
        cmd += ["-c:s", "mov_text"]
    for tipo, langs in [("a", sons), ("s", subs)]:
        for idx, lang in enumerate(langs):
            code = f"{tipo}:{idx}"
            cmd += [
                "-metadata:s:" + code,
                "language=" + CODES[lang],
                "-metadata:s:" + code,
                "handler_name=" + NAMES[lang],
                "-disposition:" + code,
                "default" if not idx and tipo == "a" else "0",
            ]
    tmp = TMP / (destino.stem + ".novo.mp4")
    subprocess.run([*cmd, "-movflags", "+faststart", tmp], check=True)
    tmp.replace(destino)


def kit():
    s = json.loads((AQUI / "youtube.json").read_text())
    with ZipFile(KIT, "w", compression=ZIP_DEFLATED, compresslevel=5) as z:
        z.write(OUT / "UDR_Noite_Capa.jpg", "UDR_Noite_Capa.jpg")
        for lg in LANG:
            f = OUT / f"UDR_Noite.{lg}.srt"
            z.write(f, "legendas/" + f.name)
            r = s["idiomas"][lg]
            z.writestr(
                f"textos/{lg}.txt", r["title"] + "\n\n" + r["description"] + "\n"
            )
        for lg in AUDIO:
            f = OUT / f"UDR_Noite_{lg}.m4a"
            z.write(f, "audio/" + f.name)
        for name in ("musica", "efeitos", "voz_pt-BR", "voz_en"):
            z.write(TMP / (name + ".flac"), f"pistas/{name}.flac")
        for file in (
            "montagem.json",
            "roteiro.tsv",
            "youtube.json",
            "qualidade.json",
            "capa.jpg",
        ):
            z.write(AQUI / file, file)
    with ZipFile(KIT) as z:
        assert not z.testzip()
        for lg in LANG:
            name = f"UDR_Noite.{lg}.srt"
            assert z.read("legendas/" + name) == (AQUI / "legendas" / name).read_bytes()
        for lg in AUDIO:
            name = f"UDR_Noite_{lg}.m4a"
            assert z.read("audio/" + name) == (OUT / name).read_bytes()
    lines = []
    for f in (YT, MULTI, KIT):
        with f.open("rb") as stream:
            lines.append(
                hashlib.file_digest(stream, "sha256").hexdigest() + "  " + f.name + "\n"
            )
    MANIFEST.write_text("".join(lines))
    shutil.copyfile(MANIFEST, AQUI / MANIFEST.name)


if __name__ == "__main__":
    empacotar(YT)
    empacotar(MULTI, True)
