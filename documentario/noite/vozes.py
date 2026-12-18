"""Síntese original, sem áudio extraído do longa."""

from base import AUDIO, roteiro
from edicao import escolher
from locucao import grava
from texto import SR


def tomadas():
    for cena in roteiro():
        for lg in AUDIO:
            grava(cena, lg)
        yield cena, escolher(cena, True)


if __name__ == "__main__":
    for cena, takes in tomadas():
        print(
            cena["key"],
            " | ".join(
                f"{lg}: {m['cut'] / SR:.2f} + {(m['samples'] - m['cut']) / SR:.2f} = {m['samples'] / SR:.2f}"
                for lg, m in takes.items()
            ),
            flush=True,
        )
