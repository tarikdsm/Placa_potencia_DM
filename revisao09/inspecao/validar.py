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
    t.wait_for_function("montagem.r.info.render.triangles===387126")
    assert calc("montagem.obj.length") == 520
    assert calc("nomes.length===119 && Object.keys(pinos).length===313 && Object.keys(redes).length===69")
    assert calc("Object.values(pinos).filter(p=>p.grade==='-').length===13")
    assert calc("""['PQ9','PQ16','PQ17'].every(r=>{
       const p=pecas[r];
       return p.aba.termica && p.aba.num==='5' && p.aba.net===p.pads[4].net &&
          p.pads.length===8 && p.pads.every((pin,i)=>pin.name===(i<3?'S':i===3?'G':'D'))
    })""")
    assert calc("Object.values(pinos).filter(p=>p.grade==='-'&&pecas[p.ref].status===1).length===8")
    assert calc("Object.keys(D.fotos).length===23+Object.keys(D.micro).length && D.rota.tracks.length===583")
    assert calc("['M11','M12','M13','M14'].every(id=>D.fotos[id] && D.micro[id])")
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
    assert calc("Object.keys(D.alinhadas).length===13")
    for n in calc("Object.keys(D.alinhadas)"):
        t.select_option("#tomada", n)
        t.wait_for_function(f"mapa.numero==='{n}' && mapa.foto.complete && mapa.foto.naturalWidth > 180")
        assert calc(f"contemFoto('{n}',...D.alinhadas['{n}'].borda[0])")
    buscar("C25.2")
    assert calc("u.pino==='C25.2' && u.rede==='V22_BR'")
    for n in ["7", "8", "22"]:
        clicar(f'#detalhes [data-alinhar="{n}"]')
        t.wait_for_function(f"mapa.numero==='{n}' && mapa.foto.complete")
        assert calc("mapa.zoom>=6 && mapa.x === pinos['C25.2'].x")
    t.keyboard.press("f")
    assert calc("u.traco==='original'")
    acao("voltar-foto")
    assert calc("u.traco==='tudo'")
    buscar("U9.3")
    assert calc("u.rede==='U9_3' && redes[u.rede].length===2")
    buscar("R58.2")
    assert calc("u.rede==='R58_59'")
    t.select_option("#percursos", "original")
    acao("face-F")
    assert calc("u.face==='F' && u.traco==='tudo'")
    acao("face-B")
    buscar("PQ17.5")
    assert calc("u.rede==='SW' && u.face==='F' && mapa.ilhas.filter(p=>p.termica).length===3")
    assert "extensão da ilha 5" in t.inner_text("#detalhes")
    buscar("S34")
    assert calc("u.marca")
    acao("limpar")
    acao("abertos")
    assert t.locator("#detalhes [data-pino]").count() == 13
    assert calc("""()=>{const a=alvos.flatMap(a=>a.pontos.map(p=>p[0]));
        return new Set(a).size===13 && a.every(k=>pinInfo(k).grade==='-')}""")
    for i, n in enumerate([6, 2, 5]):
        acao("guia-fotos")
        clicar(f'[data-guia="{i}"]')
        t.wait_for_selector('.guiaFoto canvas[data-pronta="1"]')
        assert t.locator(".guiaPins [data-localizar]").count() == n
        assert calc("""()=>{const c=document.querySelector('.guiaFoto canvas');
        const dados=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
        return dados.filter((v,i)=>i%4===1 && v>50).length>50000}""")
        clicar("#guiaSinais")
        assert not t.is_visible(".guiaFoto svg")
        clicar("#guiaSinais")
        assert t.is_visible(".guiaFoto svg")
        t.keyboard.press("Escape")
    acao("guia-fotos")
    clicar('[data-guia="1"]')
    clicar('[data-localizar="PR11.2"]')
    assert calc("u.pino==='PR11.2' && u.face==='F' && !$('modal').open")
    acao("abertos")
    clicar('#detalhes [data-pino="U4.4"]')
    assert calc("!u.rede && u.face==='B' && u.ref==='U4'")
    acao("origem")
    clicar("#detalhes [data-foto=M01]")
    assert t.is_visible("#modal img")
    t.keyboard.press("Escape")
    for ref, micro in [("C23", "M11"), ("XC5", "M12"), ("XQ1", "M13"), ("XQ1", "M14")]:
        buscar(ref)
        assert calc("u.ref") == ref
        clicar(f"#detalhes [data-foto={micro}]")
        t.wait_for_function("document.querySelector('#foto-unica')?.naturalWidth>500")
        assert micro in t.inner_text("#mtitulo")
        if ref == "XQ1":
            assert calc("document.querySelector('#foto-unica').style.filter.includes('brightness')")
            acao("luz-foto")
            assert calc("document.querySelector('#foto-unica').style.filter==='none'")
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
    assert total == 42 and calc("Object.keys(D.ensaios).length") == total
    assert calc("Math.abs(Math.max(...D.ensaios.xq25.detalhe_V)-695.32) < 0.02")
    assert calc("Math.abs(Math.min(...D.ensaios.carga_TI.detalhe_V)-52.853) < .001")
    assert calc("Math.abs(Math.max(...D.ensaios.rampa_TI.saida_V)-62.271) < .001")
    assert calc("Math.abs(Math.max(...D.ensaios.retorno_coss.detalhe_V)-89.849)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.retorno_dx.detalhe_V)-113.992)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.preto_xq.lento_V)-76.449)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.passo_curva.fino_V)-114.429)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.passo_fixo.fino_V)-126.051)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.d6_canal.analogo_V)-96.493)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.sl_filme.sl_V)-151.192)<.002")
    assert calc("Math.abs(Math.max(...D.ensaios.sl_coss.sl_V)-95.981)<.002")
    for ensaio, valor in [("dx100", 100), ("dx111", 111)]:
        t.select_option("#experiencia", "dx")
        t.select_option("#escolha", ensaio)
        assert calc("scope.vals[1].v[scope.cursor] === scope.vals[1].max")
        assert calc(
            f"Math.abs(Math.max(0,(scope.vals[0].max-{valor})/(146-{valor})*4.099+.001)-scope.vals[1].max)<1e-5"
        )
    t.select_option("#experiencia", "h8")
    assert calc("scope.tempo[0] === -50 && scope.tempo.at(-1) === 220")
    assert calc("scope.vals.every(a=>Math.abs(a.v[scope.tempo.indexOf(0)]-2.2)<.0001)")
    t.select_option("#experiencia", "retorno")
    assert calc("scope.vals[0].v[scope.cursor] === scope.vals[0].max && scope.e.unidade==='ns'")
    t.select_option("#experiencia", "filtro")
    t.select_option("#escolha", "filtro50")
    assert calc("scope.freq && scope.tempo[0]===.01 && scope.tempo.at(-1)===10000")
    with t.expect_download() as ac:
        acao("baixar")
    assert ac.value.suggested_filename == "filtro50-amostras.csv"
    assert ac.value.path().read_text().splitlines()[0] == "frequencia_Hz;A_dB;B_dB"
    t.select_option("#experiencia", "tempo")
    with t.expect_download() as d:
        acao("baixar")
    assert d.value.suggested_filename == "pausa-amostras.csv"
    for w, h in [(390, 844), (360, 740), (820, 390), (1024, 648), (1440, 900)]:
        t.set_viewport_size({"width": w, "height": h})
        acao("ver-curvas")
        for serie in ["ponte", "filtro", "xq1", "lm", "optica", "passo", "sl", "dx"]:
            t.select_option("#experiencia", serie)
            recortes()
        acao("ver-mapa")
        recortes()
        acao("ver-t1")
        recortes()
        clicar("#inicio")
        recortes()
    assert not paginas and not web, (paginas, web)
    print("520 malhas · 387.126 triângulos · 3 fios · 13 pendências · 42 séries · 5 tamanhos de tela")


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
