"""Compara um traçado de CS_PRI com a R09 sem trocar o esquema ou gerar saídas industriais."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from medir import DIR, REV, ler

RAIZ = REV.parent
sys.path.insert(0, str(REV / "modelo"))
import pcb
from trilhas import DADOS, NOME, PCB, Model

PASTA = RAIZ / ".local/r09/faces"
ORIGINAL = PCB / (NOME + ".kicad_pcb")
DESTINO = PCB / (NOME + "_Comparacao.kicad_pcb")
ALVOS = ("CS_PRI", "G_PRI")


def trechos():
    dados = json.loads((DADOS / "roteamento.json").read_text())
    leitura = json.loads((DIR / "leitura.json").read_text())
    eixos = {r["id"]: r["p"] for r in leitura["faixas"]}
    marca = {r["ponto"]: (float(r["x_mm"]), float(r["y_mm"])) for r in ler(DIR / "referencias.csv")}
    for tag, pts in eixos.items():
        if tuple(pts[0]) != marca[tag] and tuple(pts[-1]) != marca[tag]:
            raise ValueError(f"Rever posição de {tag}")

    # Preserva a solução original exceto pelo ramo estreito de CS_PRI e a porta.
    m = Model()
    for face, net, largura, p, q, base in dados["tracks"]:
        if net == "G_PRI" or (net == "CS_PRI" and largura == 0.26):
            continue
        m.add(net, face, largura, [p, q], base)
    for x, y, net, dia, furo in dados["vias"]:
        if net not in ALVOS:
            m.via(net, (x, y), dia, furo)
    m.planes = dados["planes"]

    g, h = marca["G"], marca["H"]
    m.via("CS_PRI", g)
    m.via("CS_PRI", h)
    m.add("CS_PRI", "B", 0.32, eixos["G"], "foto")
    m.add("CS_PRI", "F", 0.32, [g, eixos["H"][0]], "manual")
    m.add("CS_PRI", "F", 0.32, eixos["H"], "foto")
    m.add("CS_PRI", "B", 0.48, [h, (27.0785, 60.2285), "R21.1"], "manual")

    # Evita a janela onde se vê máscara escura ao lado de XSM1.
    # A rota de porta continua uma hipótese geométrica.
    m.objs.append((0, 2, 13.41, 59.05, 13.57, 59.21, 0, 0))
    if not m.auto("XSM1.2", "XQ1.1", "G_PRI", 0.23):
        raise RuntimeError("Não foi possível procurar a rota hipotética da porta")
    rotas = {"tracks": m.tracks, "vias": m.vias, "planes": m.planes}
    for chave in ("tracks", "vias"):
        k = 1 if chave == "tracks" else 2

        def outros(obj, k=k, chave=chave):
            return [json.dumps(e) for e in obj[chave] if e[k] not in ALVOS]

        if outros(dados) != outros(rotas):
            raise ValueError(f"Mudança fora das redes previstas em {chave}")
    return rotas, marca, leitura


def anotar(arquivo, marcas, leitura):
    # Camadas de desenho independentes. O cobre não é alterado por estas linhas.
    s = arquivo.read_text().rstrip()
    s = s.replace('(rev "09")', '(rev "09 • comparação óptica")')
    s = s.replace("Hipótese de interligação", "Variante de CS_PRI e G_PRI")
    s = s.replace("ESTUDO DE ENGENHARIA REVERSA    •    09", "COMPARAÇÃO ÓPTICA    •    09")
    camadas = """(39 "User.1" user "Foto frente")
      (41 "User.2" user "Foto verso")
      (43 "User.3" user "Marcas A-I")"""
    fim = '(33 "B.Fab" user)'
    if s.count(fim) != 1 or not s.endswith(")"):
        raise ValueError("Formato inesperado da placa")
    s = s.replace(fim, fim + "\n      " + camadas)
    objetos = []
    for faixa in leitura["faixas"]:
        layer = "User.1" if faixa["face"] == "F" else "User.2"
        for j, (a, b) in enumerate(zip(faixa["p"], faixa["p"][1:])):
            objetos.append(
                f'(gr_line (start {pcb.absolute(*a)}) (end {pcb.absolute(*b)}) {pcb.stroke(0.13)} (layer "{layer}") {pcb.uid("foto-" + faixa["id"] + str(j))})'
            )
    for tag, (x, y) in marcas.items():
        dx, dy = leitura["pontos"][tag][-2:]
        objetos.append(
            f'(gr_circle (center {pcb.absolute(x, y)}) (end {pcb.absolute(x + 0.46, y)}) {pcb.stroke(0.095)} (fill none) (layer "User.3") {pcb.uid("marca-" + tag)})'
        )
        objetos.append(
            f'(gr_text "{tag}" (at {pcb.absolute(x + dx, y + dy)}) (layer "User.3") {pcb.uid("ref-" + tag)} {pcb.font(0.62)})'
        )
    objetos.append(
        f'(gr_text "G e H em CS_PRI por hipótese. A ligação sob a cola e o caminho da porta continuam incertos." (at {pcb.absolute(50, 83)}) (layer "Cmts.User") {pcb.uid("aviso-variante")} {pcb.font(0.92)})'
    )
    arquivo.write_text(s[:-1] + "\n" + "\n".join(objetos) + "\n)\n")


def inspecionar(placa, preencher=False):
    cli = shutil.which("kicad-cli")
    if not cli:
        raise FileNotFoundError("kicad-cli")
    rel = PASTA / "variacao-drc.json"
    args = ["--refill-zones", "--save-board"] if preencher else []
    subprocess.run(
        [
            cli,
            "pcb",
            "drc",
            "--exit-code-violations",
            "--format",
            "json",
            "--schematic-parity",
            *args,
            "-o",
            str(rel),
            str(placa),
        ],
        check=True,
    )
    r = json.loads(rel.read_text())
    if any(r[k] for k in ("violations", "unconnected_items", "schematic_parity")):
        raise ValueError(rel)
    txt = placa.read_text()
    for layer in ("User.1", "User.2", "User.3"):
        if f'(layer "{layer}")' not in txt:
            raise ValueError(layer)
    return txt


def comparar_placa(arquivo, rotas, marcas=None, leitura=None):
    """Confere as coordenadas que o KiCad gravou, já com zonas preenchidas.

    O DRC detecta violações elétricas. Só ele não detectaria a troca entre
    duas soluções de roteamento válidas nem um desvio entre o HTML e a placa.
    """
    texto = arquivo.read_text()

    def campos(s, nome):
        obj = re.search(r"\(" + nome + r"\s+([^()]+)\)", s)
        if obj is None:
            raise ValueError((nome, s[:220]))
        return obj[1].strip().strip('"')

    def items(n):
        return re.findall(r"^\t\(" + n + r"\n(.*?)^\t\)$", texto, flags=re.MULTILINE | re.DOTALL)

    def xy(s):
        return tuple(round(float(v), 5) for v in s.split())

    def ponto(p):
        return xy(pcb.absolute(*p))

    def extremos(a, b):
        return tuple(sorted([a, b]))

    def cobre(s):
        return campos(s, "layer").split(".")[0], campos(s, "net").removeprefix("/")

    def comparar(grupo, esperado, obtido):
        a, b = Counter(esperado), Counter(obtido)
        if a != b:
            raise ValueError(f"{arquivo.name} · {grupo} · faltam {list(a - b)[:2]}, sobram {list(b - a)[:2]}")

    comparar(
        "segmentos",
        ((f, n, float(w), extremos(ponto(p), ponto(q))) for f, n, w, p, q, _ in rotas["tracks"]),
        (
            (*cobre(s), float(campos(s, "width")), extremos(xy(campos(s, "start")), xy(campos(s, "end"))))
            for s in items("segment")
        ),
    )
    comparar(
        "vias",
        ((ponto([x, y]), n, d, h) for x, y, n, d, h in rotas["vias"]),
        (
            (
                xy(campos(s, "at")),
                campos(s, "net").removeprefix("/"),
                float(campos(s, "size")),
                float(campos(s, "drill")),
            )
            for s in items("via")
        ),
    )
    comparar(
        "contornos",
        ((f, n, tuple(ponto(p) for p in pts)) for f, n, pts in rotas["planes"]),
        (
            (*cobre(s), tuple(xy(p) for p in re.findall(r"\(xy ([^()]+)\)", s.split("(filled_polygon")[0])))
            for s in items("zone")
        ),
    )
    if marcas is not None:
        comparar(
            "referências",
            (ponto(p) for p in marcas.values()),
            (xy(campos(s, "center")) for s in items("gr_circle") if campos(s, "layer") == "User.3"),
        )
        comparar(
            "leitura",
            (
                ("User.1" if t["face"] == "F" else "User.2", extremos(ponto(p), ponto(q)))
                for t in leitura["faixas"]
                for p, q in zip(t["p"], t["p"][1:])
            ),
            (
                (campos(s, "layer"), extremos(xy(campos(s, "start")), xy(campos(s, "end"))))
                for s in items("gr_line")
                if campos(s, "layer") in {"User.1", "User.2"}
            ),
        )


def principal(verificar=False):
    PASTA.mkdir(parents=True, exist_ok=True)
    original = ORIGINAL.read_bytes()
    comparar_placa(ORIGINAL, json.loads((DADOS / "roteamento.json").read_text()))
    rotas, marcas, leitura = trechos()
    delta = {
        "tracks": [r for r in rotas["tracks"] if r[1] in ALVOS],
        "vias": [r for r in rotas["vias"] if r[2] in ALVOS],
    }
    tab = DIR / "variacao.json"
    with tempfile.TemporaryDirectory(dir=PASTA) as tmp:
        pasta = Path(tmp)
        for ext in (".kicad_pro", ".kicad_sch"):
            shutil.copy2(PCB / (NOME + ext), pasta / (NOME + ext))
        placa = pasta / (NOME + ".kicad_pcb")
        if verificar:
            for p in ["fp-lib-table", "UDR09.pretty"]:
                (pasta / p).symlink_to(PCB / p)
            shutil.copy2(DESTINO, placa)
            inspecionar(placa)
            if json.loads(tab.read_text()) != json.loads(json.dumps(delta)):
                raise ValueError("A tabela de trajetos está desatualizada")
        else:
            # O gerador grava a biblioteca no diretório temporário.
            local, biblioteca = pcb.PCB, pcb.LIB
            try:
                pcb.PCB = pasta
                pcb.LIB = pasta / "UDR09.pretty"
                pcb.placa(rotas)
            finally:
                pcb.PCB, pcb.LIB = local, biblioteca
            anotar(placa, marcas, leitura)
            texto = inspecionar(placa, preencher=True)
            inspecionar(placa)
            comparar_placa(placa, rotas, marcas, leitura)
            DESTINO.write_text(texto)
            tab.write_text(json.dumps(delta, ensure_ascii=False, indent=2) + "\n")
    comparar_placa(DESTINO, rotas, marcas, leitura)
    if original != ORIGINAL.read_bytes():
        raise RuntimeError("A placa de referência mudou")
    print(
        DESTINO.name,
        len(rotas["tracks"]),
        "segmentos,",
        len(rotas["vias"]),
        "vias,",
        dict(Counter(r[-1] for r in rotas["tracks"])),
    )


if __name__ == "__main__":
    principal("--conferir" in sys.argv)
