"""Arquivo de distribuição com a seleção explícita de bancos, curvas e relatórios."""

import sys

from modelos import PASTA, TRABALHO

COLUNAS = (
    "comparacao.csv",
    "divisores.csv",
    "ciclos.csv",
    "lm_carga.csv",
    "lm_h8.csv",
    "portas_h8.csv",
    "comparar_h8.csv",
    "h8.png",
    "lm_rampa.csv",
    "portas.csv",
    "referencia.csv",
    "resumo.json",
    "optica.png",
    "lm5121.png",
)


def pacote(nomes):
    sys.path.append(str(PASTA.parent))
    from arquivos_spice import compactar

    compactar("Ensaios_TI_UDR", PASTA, TRABALHO, nomes, COLUNAS)
