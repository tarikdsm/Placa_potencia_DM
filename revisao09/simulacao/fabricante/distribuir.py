"""Arquivo de distribuição com a seleção explícita de bancos, curvas e relatórios."""

import hashlib
import tempfile
import zipfile
from pathlib import Path

from modelos import PASTA, RAIZ, RESULTADOS, TRABALHO

COLUNAS = (
    "comparacao.csv",
    "divisores.csv",
    "ciclos.csv",
    "lm_carga.csv",
    "lm_rampa.csv",
    "portas.csv",
    "referencia.csv",
    "resumo.json",
    "optica.png",
    "lm5121.png",
)


def digerir(arquivo):
    with arquivo.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pacote(nomes):
    saida = RAIZ / "resultados"
    saida.mkdir(exist_ok=True)
    destino = saida / "Ensaios_TI_UDR.zip"
    arqs = {"README.md": PASTA / "README.md"}
    arqs.update({"resultados/" + s: RESULTADOS / s for s in COLUNAS})
    for caso in nomes:
        for ext in (".raw", ".log", ".cir"):
            p = TRABALHO / (caso + ext)
            if p.name != caso + ext:
                raise ValueError("Nome de ensaio inválido")
            with p.open("rb") as f:
                teste = f.read(16384) if ext == ".raw" else f.read()
            if b"/home/" in teste or b"/tmp/" in teste or b".subckt " in teste.lower():
                raise ValueError(f"Revisar o conteúdo de {p.name}")
            arqs["ensaios/" + p.name] = p

    assinaturas = {s: digerir(p) for s, p in arqs.items()}
    base = "Ensaios_TI_UDR/"
    soma = "".join(f"{sha}  {s}\n" for s, sha in assinaturas.items())
    with tempfile.TemporaryDirectory(dir=saida) as t:
        tmp = Path(t) / destino.name
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            for s, p in arqs.items():
                z.write(p, base + s)
            z.writestr(base + "SHA256SUMS.txt", soma)
        with zipfile.ZipFile(tmp) as z:
            if len(z.namelist()) != len(arqs) + 1 or z.read(base + "SHA256SUMS.txt").decode() != soma:
                raise ValueError("Manifesto inválido")
            for s, sha in assinaturas.items():
                with z.open(base + s) as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                        raise ValueError(f"Conteúdo inválido em {s}")
        tmp.replace(destino)
    print(
        f"{destino} · {len(nomes)} ensaios · {len(arqs)} arquivos verificados · {destino.stat().st_size:,} B"
    )
