"""Teste de integração do HTML offline com Chrome e Playwright."""

import argparse
import hashlib
from pathlib import Path

from playwright.sync_api import sync_playwright

REV = Path(__file__).resolve().parents[1]
PASTA = REV / "3d"


def testar(browser, sem_gpu):
    paginas = []
    web = []
    t = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    t.set_default_timeout(30000)
    t.on("pageerror", lambda exc: paginas.append(str(exc)))
    t.on("request", lambda req: web.append(req.url) if req.url.startswith("http") else None)
    t.goto((PASTA / "Inspecao_UDR.html").as_uri(), wait_until="domcontentloaded")
    t.wait_for_selector("#carregando", state="hidden")
    calc = t.evaluate

    def clicar(seletor):
        t.locator(seletor).first.click()

    def acao(k):
        clicar('[data-acao="' + k + '"]')

    def buscar(q):
        t.fill("#filtro", q)
        t.press("#filtro", "Enter")

    def recortes():
        ob = calc(
            """()=>[...document.querySelectorAll('header,#navbaixo,#estados,#busca,#detalhes,main,body')].filter(e=>e.offsetWidth>0&&e.scrollWidth>e.clientWidth+2).map(e=>e.id||e.tagName)"""
        )
        assert not ob, ob

    assert calc("montagem.semWebGL") == sem_gpu
    if sem_gpu:
        assert t.is_visible("#reserva")
        acao("ver-mapa")
        assert t.is_visible("#mapa")
        acao("ver-curvas")
        assert t.is_visible("#curva")
        assert not paginas and not web, (paginas, web)
        return
    t.wait_for_function("montagem.r.info.render.triangles===383466")
    assert calc("montagem.obj.length") == 517
    assert calc("nomes.length===119 && Object.keys(pinos).length===313 && Object.keys(redes).length===60")
    assert calc("Object.values(pinos).filter(p=>p.grade==='-').length===34")
    assert calc("Object.values(pinos).filter(p=>p.grade==='-'&&pecas[p.ref].status===1).length===12")
    assert calc("Object.keys(D.fotos).length===33 && D.rota.tracks.length===572")
    assert calc("Object.values(pinos).filter(p=>p.net).every(p=>redes[p.net].some(z=>z.key===p.key))")
    glb = t.evaluate("""async()=>{const x=Uint8Array.from(atob(GLB),a=>a.charCodeAt(0));
      const sha=await crypto.subtle.digest('SHA-256',x);
      return Array.from(new Uint8Array(sha),i=>i.toString(16).padStart(2,'0')).join('')}""")
    assert glb == hashlib.sha256((PASTA / "UDR_09.glb").read_bytes()).hexdigest()
    recortes()
    acao("vista-B")
    t.wait_for_function("document.querySelector('#etiquetas [data-ref=PU1]')")
    clicar("#etiquetas [data-ref=PU1]")
    assert calc("u.ref") == "PU1" and t.locator("#detalhes [data-pino]").count() == 21
    for fio, pino, net, solda in [
        ("WHITE", "A", "V22_BR", "S33"),
        ("BLACK", "B", "RET_SW", "S32"),
        ("YELLOW", "C", "HOT", "S24"),
    ]:
        buscar("T1_" + fio)
        assert calc("[u.modo,u.pino,u.rede,pinos[u.pino].spot]") == ["mapa", "T1." + pino, net, solda]
        buscar(solda)
        assert calc("u.pino") == "T1." + pino
    buscar("S34")
    assert calc("u.marca")
    acao("limpar")
    acao("abertos")
    assert t.locator("#detalhes [data-pino]").count() == 34
    clicar('#detalhes [data-pino="U4.4"]')
    assert calc("!u.rede && u.face==='B' && u.ref==='U4'")
    acao("origem")
    clicar("#detalhes [data-foto=M01]")
    assert t.is_visible("#modal img")
    t.keyboard.press("Escape")
    acao("ver-t1")
    for k in ["N1", "N2", "N3", "N4", "folha", "faixa"]:
        clicar('#detalhes [data-camada="' + k + '"]')
        assert calc("u.camada") == k
    clicar("#detalhes [data-fio=C]")
    acao("solda")
    assert calc("u.pino") == "T1.C"
    acao("ver-curvas")
    total = 0
    for k, opcoes in calc("Object.entries(experiencias).map(([k,o])=>[k,Object.keys(o.arquivos)])"):
        t.select_option("#experiencia", k)
        for origem in opcoes:
            if len(opcoes) > 1:
                t.select_option("#escolha", origem)
            assert calc(
                """()=>{const t=scope.tempo; return t.length>0 && t.every((x,i)=>i===0||x>t[i-1])&&scope.vals.every(a=>a.v.length===t.length&&a.v.every(Number.isFinite))}"""
            )
            total += 1
    assert total == 12
    with t.expect_download() as d:
        acao("baixar")
    assert d.value.suggested_filename == "pausa-amostras.csv"
    for w, h in [(390, 844), (360, 740), (820, 390), (1024, 648), (1440, 900)]:
        t.set_viewport_size(dict(width=w, height=h))
        acao("ver-curvas")
        t.select_option("#experiencia", "ponte")
        recortes()
        acao("ver-mapa")
        recortes()
        acao("ver-t1")
        recortes()
        clicar("#inicio")
        recortes()
    assert not paginas and not web, (paginas, web)
    print("517 malhas · 383.466 triângulos · 3 fios · 34 pendências · 12 séries · 5 tamanhos de tela")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canal", default="chrome", help="Canal do navegador Playwright")
    args = parser.parse_args()
    with sync_playwright() as p:
        for sem_gpu in [False, True]:
            flags = (
                ["--disable-webgl"] if sem_gpu else ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"]
            )
            b = p.chromium.launch(channel=args.canal, headless=True, args=flags)
            try:
                testar(b, sem_gpu)
            finally:
                b.close()
    print("Consulta offline com e sem WebGL concluída. Sem requisições HTTP.")


if __name__ == "__main__":
    main()
