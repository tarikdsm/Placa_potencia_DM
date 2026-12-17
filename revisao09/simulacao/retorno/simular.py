"""Gera as entradas e confere a integridade dos sinais exportados pelo ngspice."""

import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from bancos import CASOS, RESISTIVOS, RESULTADOS, TRABALHO, netlist


def ler(nome):
    arq = TRABALHO / (nome + ".raw")
    log = arq.with_suffix(".log").read_text(errors="replace")
    linhas = re.search(r"No\. of Data Rows\s*:\s*(\d+)", log)
    if not linhas or re.search("aborted|timestep too small|error:|warning:|fatal", log, re.IGNORECASE):
        raise ValueError(f"Conferir {nome}.log")
    with arq.open("rb") as f:
        h, sep, _ = f.read(4096).partition(b"Binary:\n")
    if not sep or b"Flags: real" not in h:
        raise ValueError(f"Esperado binário real em {nome}")
    textos = h.decode().splitlines()
    attr = dict(l.split(":", 1) for l in textos if ":" in l and not l.startswith("\t"))
    col = [re.sub(r"^[iv]\((.+)\)$", r"\1", l.split()[1]) for l in textos if l.startswith("\t")]
    if nome in RESISTIVOS:
        ref = ["time", "drv", "gsx", "dsx", "vdrv", "vdd"]
        ini, fim = 0, 1.25e-6
    else:
        ref = ["time", "ret-sw", "gate", "out22", "out54", "vsec"] + (["vdx"] if CASOS[nome][-1] else [])
        if CASOS[nome][2].startswith("rg"):
            ref += ["gsx", "dsx"]
        ini, fim = 0.006, 0.008
    n, m = int(attr["No. Points"]), int(attr["No. Variables"])
    inicio = len(h + sep)
    if (
        n != int(linhas[1])
        or n < 10000
        or col[0] != "time"
        or m != len(ref)
        or m != len(col)
        or set(col) != set(ref)
        or arq.stat().st_size != inicio + n * m * 8
    ):
        raise ValueError(f"Falha nas colunas, tamanho ou número de pontos de {nome}")
    a = np.memmap(arq, "<f8", "r", offset=inicio, shape=(n, m))
    t = a[:, 0]
    dt = np.diff(t)
    # Em algumas bordas PULSE dois subpassos têm o mesmo tempo em ponto
    # flutuante. Manter os pontos no RAW e exigir variação desprezível.
    iguais = np.flatnonzero(dt == 0)
    if len(iguais) and (
        nome in RESISTIVOS or len(iguais) > 32 or np.max(np.abs(a[iguais + 1] - a[iguais])) > 0.001
    ):
        raise ValueError(f"Subpassos incompatíveis em {nome}")
    if (
        not np.isfinite(a).all()
        or np.any(dt < 0)
        or not (ini - 1e-12 <= t[0] <= ini + (2e-12 if ini == 0 else 50e-9) and abs(t[-1] - fim) < 1e-13)
    ):
        raise ValueError(f"Tempo ou colunas inválidas em {nome}")
    return dict(zip(col, a.T))


def obter(nome, acao="obter"):
    p = TRABALHO / (nome + ".cir")
    src = netlist(nome)
    if (
        acao != "refazer"
        and p.exists()
        and p.read_text() == src
        and all(
            q.exists() and q.stat().st_mtime_ns >= p.stat().st_mtime_ns
            for q in [p.with_suffix(".raw"), p.with_suffix(".log")]
        )
    ):
        try:
            return ler(nome)
        except ValueError:
            if acao == "conferir":
                raise
    if acao == "conferir":
        raise ValueError(f"Falta repetir o caso {nome}")
    print("ngspice", nome, flush=True)
    p.write_text(src)
    subprocess.run(
        ["ngspice", "-b", "-r", nome + ".raw", "-o", nome + ".log", p.name],
        cwd=TRABALHO,
        check=True,
        timeout=1800,
        stdout=subprocess.DEVNULL,
    )
    a = ler(nome)
    print(
        nome,
        len(a["time"]),
        "amostras, pico",
        round(a["ret-sw" if nome in CASOS else "dsx"].max(), 3),
        "V",
        flush=True,
    )
    return a


def casos(acao="obter"):
    TRABALHO.mkdir(parents=True, exist_ok=True)
    RESULTADOS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        tarefas = {n: pool.submit(obter, n, acao) for n in [*RESISTIVOS, *CASOS]}
        return {n: j.result() for n, j in tarefas.items()}


if __name__ == "__main__":
    casos()
