"""Reúne ou confere a cópia local dos downloads da edição placa-09."""

import argparse
import hashlib
import os
import tempfile
from pathlib import Path

REV = Path(__file__).resolve().parent
RAIZ = REV.parent
DESTINO = RAIZ / "resultados"
FILME = REV / "filme"
SOM = RAIZ / ".local/r09/filme"
SOMAS = "SHA256SUMS.txt"
FONTES = [
    DESTINO / "Por_dentro_da_fonte.mp4",
    DESTINO / "Por_dentro_da_fonte_legendado.mp4",
    DESTINO / "Previa_45s.mp4",
    FILME / "Por_dentro_da_fonte.pt-BR.srt",
    FILME / "capa.jpg",
    FILME / "capa_fio.jpg",
    FILME / "capa_t1.jpg",
    FILME / "descricao.txt",
    FILME / "capitulos.txt",
    FILME / "transcricao.md",
    FILME / "narracao.flac",
    SOM / "musica.flac",
    SOM / "efeitos.flac",
    SOM / "mixagem.flac",
    REV / "3d/UDR_09.glb",
    REV / "3d/UDR_09.blend",
    REV / "kicad/Circuitos.pdf",
    DESTINO / "UDR_09_KiCad.zip",
    REV / "3d/Inspecao_UDR.html",
    DESTINO / "Simulacoes_UDR.zip",
    DESTINO / "Placa_UDR_09.step.zip",
    DESTINO / "Ensaios_TI_UDR.zip",
    DESTINO / "Microscopia_UDR.zip",
    DESTINO / "Retorno_UDR.zip",
]


def soma(arquivo):
    with arquivo.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def preparar():
    """Atualiza as cópias e o manifesto local, sem publicar nem afetar o Git."""
    faltam = [str(p.relative_to(RAIZ)) for p in FONTES if not p.is_file()]
    if faltam:
        raise SystemExit("Faltam arquivos para montar o conjunto.\n" + "\n".join(faltam))
    import shutil

    with tempfile.TemporaryDirectory(dir=DESTINO) as tmp:
        linhas = []
        atualizar = []
        for p in FONTES:
            h = soma(p)
            linhas.append(f"{h}  {p.name}\n")
            if p.parent != DESTINO:
                local = Path(tmp) / p.name
                shutil.copyfile(p, local)
                if soma(local) != h:
                    raise ValueError(f"A cópia de {p.name} diverge da origem")
                atualizar.append(local)
        manifesto = Path(tmp) / SOMAS
        manifesto.write_text("".join(linhas), encoding="utf-8")
        for f in [*atualizar, manifesto]:
            os.replace(f, DESTINO / f.name)
    return DESTINO / SOMAS


def conferir(manifesto, pasta, todos):
    esperados = {p.name for p in FONTES}
    itens = {}
    for linha in manifesto.read_text(encoding="utf-8").splitlines():
        h, nome = linha.split("  ", 1)
        if (
            nome not in esperados
            or nome in itens
            or len(h) != 64
            or any(c not in "0123456789abcdef" for c in h)
        ):
            raise ValueError(f"Linha inválida no manifesto de {manifesto}")
        itens[nome] = h
    if itens.keys() != esperados:
        raise ValueError("O manifesto está incompleto")
    falhas = []
    conferidos = 0
    tamanho = 0
    for nome, valor in itens.items():
        local = pasta / nome
        if not local.is_file():
            if todos:
                falhas.append("Ausente • " + nome)
            continue
        if soma(local) != valor:
            falhas.append("Divergente • " + nome)
        else:
            conferidos += 1
            tamanho += local.stat().st_size
    if falhas:
        raise SystemExit("\n".join(falhas))
    if not conferidos:
        raise SystemExit("Nenhum arquivo da publicação encontrado em " + str(pasta))
    print(f"SHA-256 confere em {conferidos} de {len(itens)} downloads • {tamanho} bytes")
    if conferidos < len(itens):
        print(f"{len(itens) - conferidos} arquivos não estão na pasta selecionada.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    grupo = cli.add_mutually_exclusive_group()
    grupo.add_argument(
        "--preparar",
        action="store_true",
        help="Atualiza cópias da edição em resultados/ e gera as somas locais.",
    )
    grupo.add_argument("--pasta", type=Path, default=DESTINO, help="Pasta que contém os downloads.")
    cli.add_argument("--todos", action="store_true", help="Também exige os arquivos ausentes.")
    args = cli.parse_args()
    if len({p.name for p in FONTES}) != len(FONTES):
        raise ValueError("Dois downloads teriam o mesmo nome")
    manifesto = preparar() if args.preparar else REV / SOMAS
    conferir(manifesto, args.pasta, args.todos or args.preparar)


if __name__ == "__main__":
    main()
