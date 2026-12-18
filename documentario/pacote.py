"""Prepara e confere os materiais de publicação. Não envia nada à rede."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from entrega import AUDIO, MP4, sha, srt, yt
from texto import BASE, LANG, OUT, WORK

KIT = "UDR_Kit_YouTube.zip"
PISTAS = "UDR_Pistas.zip"
SOMAS = "SHA256SUMS.txt"
CAPAS = [
    "UDR_Capa_A.jpg",
    "UDR_Capa_B.jpg",
    "UDR_Capa_C_pt-BR.jpg",
    "UDR_Capa_C_en.jpg",
]
ARQUIVOS = [
    MP4,
    *map(yt, AUDIO),
    KIT,
    PISTAS,
    "UDR_Assistir.html",
    *(f"UDR_Dublagem_{l}.m4a" for l in AUDIO),
    *(f"UDR_Audio_{l}.flac" for l in AUDIO),
    *(f"UDR_Short_{l}.mp4" for l in AUDIO),
    *(f"UDR_Abertura_{l}.mp4" for l in AUDIO),
    *CAPAS,
    *(srt(l).name for l in LANG),
]
assert len(ARQUIVOS) == len(set(ARQUIVOS))


def arquivo(nome, arquivos, destino=OUT):
    """Gera o ZIP em ordem estável, sem copiar caminhos, dono ou datas do computador."""
    with TemporaryDirectory(dir=destino) as temp:
        tmp = Path(temp) / nome
        with ZipFile(tmp, "w") as pacote:
            for rel, src in sorted(arquivos.items()):
                assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
                info = ZipInfo(rel)
                info.external_attr = 0o100644 << 16
                info.compress_type = (
                    ZIP_DEFLATED
                    if src.suffix in (".txt", ".md", ".srt")
                    else ZIP_STORED
                )
                with pacote.open(info, "w") as dest, src.open("rb") as f:
                    shutil.copyfileobj(f, dest, 2**20)
        with ZipFile(tmp) as pacote:
            assert sorted(arquivos) == pacote.namelist()
            for rel, src in arquivos.items():
                with pacote.open(rel) as part:
                    assert hashlib.file_digest(part, "sha256").hexdigest() == sha(
                        src
                    ), rel
        os.replace(tmp, destino / nome)
    print(nome, len(arquivos), "arquivos conferidos", flush=True)


def pistas():
    arquivos = {
        "LEIA-ME.md": BASE / "pistas.md",
        "UDR_Musica.flac": WORK / "musica.flac",
        "UDR_Efeitos.flac": WORK / "efeitos.flac",
        **{f"UDR_Voz_{lg}.flac": WORK / f"voz.{lg}.flac" for lg in AUDIO},
    }
    arquivo(PISTAS, arquivos)


def kit(destino=OUT):
    youtube = BASE / "youtube"
    arquivos = {"LEIA-ME.md": youtube / "LEIA-ME.md"}
    for f in CAPAS:
        arquivos["capas/" + f] = OUT / f
    for lg in AUDIO:
        voz = f"UDR_Dublagem_{lg}.m4a"
        arquivos["audio/" + voz] = destino / voz
    for lg in LANG:
        tr = f"transcricao.{lg}.md"
        arquivos["transcricoes/" + tr] = BASE / tr
        arquivos["legendas/" + srt(lg).name] = srt(lg)
        short = f"Short.{lg}.srt"
        arquivos["short/" + short] = WORK / "short" / short
        for txt in ("descricao", "titulos", "comentario", "short"):
            arquivos[f"textos/{lg}/{txt}.txt"] = youtube / lg / (txt + ".txt")
    arquivo(KIT, arquivos, destino)


def somar():
    linhas = []
    for nome in ARQUIVOS:
        src = OUT / nome
        if not 0 < src.stat().st_size < 2**31:
            raise ValueError(f"Tamanho inválido para publicação · {nome}")
        linhas.append(f"{sha(src)}  {nome}\n")
    with TemporaryDirectory(dir=OUT) as temp:
        tmp = Path(temp) / SOMAS
        tmp.write_text("".join(linhas), encoding="utf-8")
        os.replace(tmp, OUT / SOMAS)
    print(SOMAS, len(linhas), "itens", flush=True)


def conferir(destino, todos=False):
    itens = {}
    manifesto = destino / SOMAS
    if not manifesto.is_file():
        manifesto = BASE / SOMAS
    for linha in manifesto.read_text(encoding="utf-8").splitlines():
        h, nome = linha.split("  ", 1)
        if nome not in ARQUIVOS or nome in itens or len(h) != 64:
            raise ValueError("Manifesto incompatível com esta edição")
        itens[nome] = h
    if set(itens) != set(ARQUIVOS):
        raise ValueError("Manifesto incompleto")
    n = 0
    for nome, h in itens.items():
        src = destino / nome
        if not src.is_file() and not todos:
            continue
        if not src.is_file() or sha(src) != h:
            raise SystemExit(f"Ausente ou divergente · {nome}")
        n += 1
    if not n:
        raise SystemExit("Nenhum arquivo da edição para conferir nessa pasta")
    print(f"SHA-256 confere para {n} de {len(itens)} arquivos da edição")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group()
    op.add_argument("--kit", action="store_true")
    op.add_argument("--pistas", action="store_true")
    op.add_argument("--somar", action="store_true")
    op.add_argument("--verificar", nargs="?", type=Path, const=OUT, metavar="PASTA")
    parser.add_argument(
        "--todos", action="store_true", help="exige todos os itens do manifesto"
    )
    a = parser.parse_args()
    if a.verificar:
        conferir(a.verificar, a.todos)
    elif a.todos:
        parser.error("--todos precisa de --verificar")
    elif a.kit:
        kit()
    elif a.pistas:
        pistas()
    elif a.somar:
        somar()
    else:
        kit()
        pistas()
        somar()
        conferir(OUT, True)
