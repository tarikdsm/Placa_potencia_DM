"""Distribuição dos ensaios da R09 com os dados em passo adaptativo e sem caminhos pessoais."""

import re
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA = ROOT / ".local/r09/validacao"
DEST = ROOT / "resultados/Simulacoes_UDR.zip"
CASOS = [
    "ac100",
    "ac110",
    "ac127",
    "ac220",
    "ac230",
    "ac240",
    "ac42",
    "ac68",
    "nominal",
    "limite",
    "rede230",
    "confronto",
]


def ler(arq):
    """Preserva todos os bytes das amostras e retira o caminho do circuito dos metadados."""
    data = arq.read_bytes()
    if arq.suffix == ".raw":
        enc = "utf-16-le" if data[1] == 0 else "utf-8"
        separador = "Binary:".encode(enc)
        i = data.index(separador)
        assert i < 65536
    else:
        enc = "utf-8"
        i = len(data)
    cab = data[:i].decode(enc)
    if arq.stem == "confronto":
        cab = re.sub(r"(?m)(^|: )(?:[A-Za-z]:)?[/\\][^\r\n]*?[/\\]confronto\.cir", r"\g<1>confronto.cir", cab)
    assert not any(f in cab for f in (str(ROOT), str(Path.home()), "\\home\\", "\\Users\\", "/Users/")), arq
    return cab.encode(enc) + data[i:]


def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = DEST.with_suffix(".parcial.zip")
    hashes = {}
    with ZipFile(tmp, "w", compression=ZIP_DEFLATED, compresslevel=5) as z:

        def gravar(chave, dados):
            z.writestr(chave, dados)
            hashes[chave] = sha256(dados).hexdigest()

        for nome in CASOS:
            pasta = "LTspice" if nome == "confronto" else "ngspice"
            for ext in (".cir", ".log", ".raw"):
                arq = DATA / (nome + ext)
                gravar(f"{pasta}/{arq.name}", ler(arq))
            print(nome, flush=True)
        for r in sorted((BASE / "resultados").iterdir()):
            if r.suffix in [".csv", ".png", ".json"]:
                gravar("resultados/" + r.name, r.read_bytes())
        leia = """Fonte do UniFi Dream Router · revisão 09

Resultados de simulação, sem validação por ensaio físico. Não energizar a placa.
Cada caso tem o circuito (.cir), o registro (.log) e todos os pontos originais (.raw).
O caminho pessoal foi retirado do título do arquivo e do registro do LTspice.
As amostras numéricas mantêm a sequência binária original.

ngspice 42
ac100, ac110, ac127, ac220, ac230, ac240    ponte e capacitores
ac42 e ac68                                 variações de carga e capacitância
nominal                                    127 V e dispersão de 3,34 µH
limite                                     127 V e dispersão de 25 µH
rede230                                    230 V e dispersão de 3,34 µH

LTspice 26.2.1
confronto                                  mesmo cenário de nominal

Em resultados, o resumo em JSON contém as comparações numéricas. Os CSV das
janelas usam ponto e vírgula. Consulte as condições, os limites e os programas em
https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09/simulacao
"""
        gravar("LEIA-ME.txt", leia.encode())
        z.writestr("SHA256SUMS.txt", "".join(f"{h}  {k}\n" for k, h in hashes.items()))
    with ZipFile(tmp) as z:
        for name, want in hashes.items():
            with z.open(name) as f:
                h = sha256()
                for bloco in iter(lambda: f.read(262144), b""):
                    h.update(bloco)
                assert h.hexdigest() == want, name
    tmp.replace(DEST)
    print(DEST, DEST.stat().st_size)


if __name__ == "__main__":
    main()
