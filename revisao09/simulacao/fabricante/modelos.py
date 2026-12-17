"""Obtém os dois modelos públicos de simulação da TI, somente no diretório local."""

import argparse
import hashlib
import subprocess
import tempfile
import zipfile
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[2]
TRABALHO = RAIZ / ".local" / "r09" / "fabricante"
RESULTADOS = PASTA / "resultados"
# Nome do modelo, número de literatura, membro do ZIP e assinaturas SHA-256.
MODELOS = {
    "TL431.lib": (
        "SLVM071",
        "TL431_PSPICE_AIO_30NOV2017/TL431_PSPICE/TL431.lib",
        "4088a3a91d919311cfb1b2096412100ba00a3ce2589c5d5bdb9a8bf475b57003",
        "7192f0f1383b70beaa154313ca9d73fad91a855ce4b2f67eb3ccd3414f654b42",
    ),
    "LM5121.lib": (
        "SNVM962",
        "LM5121_PSPICE_TRANS/LM5121_TRANS.lib",
        "15d8d454e5a702db133611121d94d537ffbd06e0cf15b8d752bafa3c0a7f5c6c",
        "03277ca5aea23937f26f15dd2672c5926ee02547baaff3c9f8cb3a1fe00a1f7e",
    ),
}


def sha(dados):
    return hashlib.sha256(dados).hexdigest()


def preparar(instalar=False):
    TRABALHO.mkdir(parents=True, exist_ok=True)
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    for nome, (codigo, membro, assinatura, lib) in MODELOS.items():
        destino = TRABALHO / nome
        if destino.exists() and sha(destino.read_bytes()) == lib:
            print(nome, "· identidade verificada")
            continue
        if not instalar:
            raise SystemExit(f"Falta a cópia de referência de {nome}. Execute ./dm fabricante --instalar.")
        with tempfile.TemporaryDirectory(dir=TRABALHO) as tmp:
            arq = Path(tmp) / (codigo + ".zip")
            endereco = "https://www.ti.com/lit/zip/" + codigo
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "2",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--max-time",
                    "90",
                    "-o",
                    str(arq),
                    endereco,
                ],
                check=True,
            )
            if sha(arq.read_bytes()) != assinatura:
                raise ValueError(f"O pacote {codigo} difere da versão ensaiada.")
            with zipfile.ZipFile(arq) as z:
                conteudo = z.read(membro).removeprefix(b"\xef\xbb\xbf")
            if sha(conteudo) != lib:
                raise ValueError(f"Conteúdo de {nome} difere do esperado")
            destino.write_bytes(conteudo)
        print(nome, "· instalado em", destino)
    # A compatibilidade PSpice vale apenas para as bibliotecas incluídas.
    (TRABALHO / ".spiceinit").write_text("set ngbehavior=ps\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--instalar", action="store_true", help="Obtém os modelos originais do catálogo público da TI."
    )
    preparar(p.parse_args().instalar)
