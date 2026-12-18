"""Inspeciona os controles da sala em um Chrome local isolado, sem rede."""

from __future__ import annotations

import argparse
from pathlib import Path
from time import monotonic

from playwright.sync_api import sync_playwright
from sala import NOME
from texto import LANG, OUT, WORK


def testar(folder: Path, curto: bool):
    erros = []
    with sync_playwright() as pw:
        nav = pw.chromium.launch(channel="chrome", headless=True)
        page = nav.new_page(viewport={"width": 1440, "height": 900}, offline=True)
        page.on("pageerror", lambda err: erros.append(str(err)))
        page.on(
            "console",
            lambda msg: erros.append(msg.text) if msg.type == "error" else None,
        )

        def aguardar(code, arg=None, timeout=11000):
            fim = monotonic() + timeout / 1000
            while not page.evaluate(code, arg):
                if monotonic() > fim:
                    raise AssertionError((code, erros))
                page.wait_for_timeout(40)

        page.goto((folder / NOME).as_uri())
        aguardar("film.readyState>=1 || !!film.error", timeout=12000)
        assert page.evaluate("!film.error"), erros
        aguardar("film.textTracks.length===5")
        assert page.locator("#list .row").count() == 16
        assert page.evaluate("Math.round(film.duration)") == (193 if curto else 1200)
        page.locator("#next").click()
        aguardar("film.currentTime>62 && !film.seeking")
        for lg in LANG:
            page.select_option("#sub", lg)
            aguardar(
                "key=>tracks[key].mode==='showing' && tracks[key].cues.length===376",
                arg=lg,
            )
        page.select_option("#sub", "pt-BR")
        aguardar("film.readyState>=2")
        page.evaluate("film.currentTime=68")
        aguardar("!film.seeking && film.readyState>=2")
        page.screenshot(path=WORK / "sala-grande.jpg", quality=91, full_page=True)
        page.click("#en")
        aguardar(
            "film.currentSrc.includes('_en.mp4') && film.readyState>=2 && !film.seeking"
        )
        assert abs(page.evaluate("film.currentTime") - 68) < 0.1
        assert page.evaluate(
            "tracks['pt-BR'].mode==='showing' && film.textTracks.length===5"
        )
        page.select_option("#sub", "en")
        page.fill("#q", "LM5121")
        assert page.locator("#list .row").count() >= 1
        if not curto:
            page.locator("#list .row").first.click()
            aguardar("film.currentTime>840 && !film.seeking")
        page.click("#words")
        assert page.locator("#list .row").count() == 376
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=WORK / "sala-celular.jpg", quality=90, full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.click("#chaps")
        page.click("#prev")
        if not curto:
            page.locator("#list .row").last.click()
            aguardar("film.currentTime>1145 && !film.seeking")
        page.evaluate("film.play()")
        t = page.evaluate("film.currentTime")
        page.click("#pt")
        aguardar(
            "!film.paused && film.currentSrc.includes('pt-BR') && film.readyState>=2 && !film.seeking"
        )
        assert abs(page.evaluate("film.currentTime") - t) < 1.5
        page.evaluate("film.pause()")
        assert page.evaluate(
            "tracks.en.mode==='showing' && tracks.en.cues.length===376"
        )
        assert not erros, erros
        nav.close()
    print(
        "Sala conferida em desktop e celular, com capítulos, busca, 5 legendas e reprodução bilíngue"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--teste", action="store_true")
    parcial = p.parse_args().teste
    testar(WORK / "controle" if parcial else OUT, parcial)
