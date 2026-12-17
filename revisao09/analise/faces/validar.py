"""Ensaios do comparador local, incluindo matrizes CSS, cadastros e uso em tela pequena."""

import argparse
import math
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import medir
from gerar import DESTINO
from medir import ANCORAS, DIR, REV, ler
from playwright.sync_api import sync_playwright

PASTA = REV.parent / ".local/r09/faces"


def repetir():
    """Repete as observações em um diretório vazio, sem reescrever as tabelas publicadas."""
    with TemporaryDirectory(dir=PASTA) as tmp:
        root = Path(tmp)
        shutil.copyfile(DIR / "marcas.csv", root / "marcas.csv")
        try:
            medir.DIR = root
            medir.principal()
        finally:
            medir.DIR = DIR
        for nome in ["frente", "centros", "referencias", "eixos", "diagonal"]:
            p = nome + ".csv"
            if ler(root / p) != ler(DIR / p):
                raise ValueError("Tabela desatualizada em " + p)
    linhas = ler(DIR / "diagonal.csv")
    for l in linhas:
        y = float(l["y_em_x13_45_mm"])
        if abs(y - 58.02) >= abs(y - 59.14):
            raise ValueError(l)
    assert len(linhas) == 60 and len(ler(DIR / "eixos.csv")) == 124


def abrir(contexto, erros, solicitacoes, alvo=""):
    page = contexto.new_page()
    page.set_default_timeout(8000)
    page.on("pageerror", lambda e: erros.append(str(e)))
    page.on("console", lambda m: erros.append(m.text[:160]) if m.type == "error" else None)
    page.on(
        "request",
        lambda req: solicitacoes.append(req.url[:75]) if not req.url.startswith(("file:", "data:")) else None,
    )
    page.goto(DESTINO.as_uri() + alvo, wait_until="load")
    pronto(page)
    return page


def pronto(page):
    page.evaluate("""async()=>{
      await document.fonts.ready
      await Promise.all(["imgF","imgB"].map(id=>document.getElementById(id).decode()))
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
    }""")


def garantir_layout(page):
    pronto(page)
    erros = page.evaluate("""()=>{
      const erros=[];
      if(document.documentElement.scrollWidth>innerWidth)erros.push('largura da página')
      for(const e of document.querySelectorAll('header,aside,#mesa,.modos,.rodape,#letras,.grupo,button,dialog[open],.controle,select,#titulo,#legenda,#detalhe,.registro,.trilhas')){
        if(!e.getClientRects().length)continue
        const r=e.getBoundingClientRect()
        if(r.left<-.5||r.right>innerWidth+.5||e.scrollWidth>e.clientWidth+2)
          erros.push([e.id||e.tagName,r.left,r.right,e.scrollWidth,e.clientWidth])
      }
      for(const grup of document.querySelectorAll('.modos,.acoes,.ajustes,.grupo,#letras')){
        let prev=null
        for(const el of grup.children){
          const r=el.getBoundingClientRect()
          if(!r.width)continue
          if(prev&&prev.right>r.left+.2&&r.top<prev.bottom-.2)erros.push('sobreposição '+grup.id)
          prev=r
        }
      }
      return erros
    }""")
    assert not erros, (page.viewport_size, erros)


def projecao(page):
    marcas = ler(DIR / "marcas.csv")
    dados = {(d["foto"], d["ponto"]): d for d in ler(DIR / "centros.csv")}
    assert len(marcas) == len(dados) == 30
    total = 0
    for n in sorted(medir.matrizes()):
        face = "F" if n in ANCORAS else "B"
        page.select_option("#foto" + face, str(n))
        pronto(page)
        pares = [r for r in marcas if int(r["foto"]) == n]
        pixels = [[float(r["u_original"]), float(r["v_original"])] for r in pares]
        coords = page.evaluate(
            """([face,pixels])=>{
          const img=document.getElementById('img'+face),v=document.getElementById("vista")
          if(!img.naturalWidth||!img.naturalHeight||img.width!==img.naturalWidth||img.height!==img.naturalHeight)throw Error("Grade de pixels")
          const m=img.computedStyleMap().get("transform").toMatrix();
          const escala=parseFloat(document.querySelector("#barra").style.width)/parseFloat(document.querySelector("#tamanho").textContent.replace(',','.'))
          return pixels.map(([u,vv])=>{
            const p=m.transformPoint(new DOMPoint(u+.5,vv+.5))
            return [(p.x/p.w-v.clientWidth/2)/escala+18.7,(p.y/p.w-v.clientHeight/2)/escala+60.6]
          })
        }""",
            [face, pixels],
        )
        for r, xy in zip(pares, coords, strict=True):
            alvo = dados[(r["foto"], r["ponto"])]
            assert math.dist(xy, list(map(float, (alvo["x_mm"], alvo["y_mm"])))) < 0.002, (alvo, xy)
            total += 1
    assert total == 30
    page.click("#repor")
    return total


def procurar(page, k):
    page.fill("#consulta", k)
    page.press("#consulta", "Enter")
    pronto(page)


def navegar(page):
    for c in "ABCDEFGHI":
        page.get_by_role("button", name=c + " · ", exact=False).first.click()
        assert "PONTO " + c in page.inner_text("#rotulo")
        assert page.url.endswith("#" + c)
    page.click("#repor")
    for k, resultado in [
        ("T1_YELLOW", "S24"),
        ("T1_WHITE", "S33"),
        ("T1_BLACK", "S32"),
        ("S24", "T1.C"),
        ("S34", "Borda"),
        ("u4.10", "U4.10"),
        ("R34.2", "R34.2"),
        ("XSM2.1", "XSM2.1"),
        ("M11", "C23"),
        ("M12", "XC5"),
        ("M13", "XQ1"),
        ("M14", "XQ1"),
    ]:
        procurar(page, k)
        assert resultado in page.inner_text("#titulo"), k
        if k.startswith("M"):
            assert page.input_value("#microLista") == k
            assert page.locator("#micro").is_visible()
            page.keyboard.press("Escape")
        if k == "u4.10":
            assert "EM ABERTO" in page.inner_text("#rotulo")
    page.click("#repor")
    page.click("#abrirMicro")
    assert page.input_value("#microLista") == "M14"
    for i in range(1, 15):
        page.click("#proxima")
        assert page.input_value("#microLista") == f"M{i:02}"
        page.eval_on_selector("#ampliada", "im=>im.decode()")
        assert page.inner_text("#inscricao") and page.inner_text("#microNota")
    page.locator("#microRefs button").first.click()
    assert "XQ1" in page.inner_text("#titulo")
    page.click("#repor")
    page.fill("#consulta", "<img src='erro'>")
    assert "Nenhum resultado" in page.inner_text("#sugestoes")
    page.press("#consulta", "Escape")
    page.fill("#consulta", "R20")
    page.press("#consulta", "ArrowDown")
    page.press("#consulta", "Enter")
    assert page.url.endswith("#R20.1")
    page.fill("#consulta", "R20")
    page.press("#consulta", "ArrowUp")
    page.press("#consulta", "Escape")
    page.click("#repor")


def interacoes(page):
    page.click("#repor")
    caixa = page.locator("#vista").bounding_box()
    x, y, w, h = [caixa[k] for k in ("x", "y", "width", "height")]
    a, b = x + w * 0.52, y + h * 0.45
    page.mouse.move(a, b)
    page.mouse.down()
    page.mouse.move(x + w * 0.77, b, steps=8)
    page.mouse.up()
    assert abs(int(page.input_value("#corte")) - 770) <= 3
    page.click('[data-modo="fusao"]')
    assert page.locator("#linha").is_hidden()
    assert abs(float(page.eval_on_selector("#faceB", "e=>e.style.opacity")) - 0.77) < 0.005
    page.click("#soB")
    assert page.input_value("#corte") == "1000"
    page.click("#soF")
    assert page.input_value("#corte") == "0"
    page.click('[data-modo="corte"]')
    assert page.input_value("#corte") == "500"
    page.click("#repor")

    def overlay():
        return page.eval_on_selector("#grafico", "e=>e.toDataURL()")

    obs = overlay()
    page.keyboard.press("2")
    r09 = overlay()
    page.keyboard.press("3")
    variante = overlay()
    assert len({obs, r09, variante}) == 3
    page.keyboard.press("f")
    assert page.eval_on_selector(
        "#grafico", "e=>!e.getContext('2d').getImageData(0,0,e.width,e.height).data.some(x=>x)"
    )
    page.keyboard.press("1")
    assert overlay() == obs
    page.check("#originais")
    assert overlay() != obs
    page.check("#perfis")
    for n in (7, 8, 18, 20, 21):
        page.select_option("#fotoB", str(n))
        assert ("Foto " + f"{n:02}" + " · ") in page.inner_text("#amostras")
    page.click("#repor")
    page.select_option("#fotoB", "16")
    assert page.is_visible("#alerta")
    page.click("#centrarFoto")
    assert page.is_hidden("#alerta")
    page.click("#repor")
    page.click("#regua")
    escala = page.evaluate(
        """()=>parseFloat(document.getElementById('barra').style.width)/parseFloat(document.getElementById('tamanho').textContent.replace(',','.'))"""
    )
    page.mouse.click(x + 0.16 * w, y + 0.44 * h)
    page.mouse.click(x + 0.16 * w + escala * 5, y + 0.44 * h)
    medida = page.inner_text("#medida")
    assert medida.startswith("≈") and abs(float(medida.split()[1].replace(",", ".")) - 5) < 0.07, medida
    page.keyboard.press("Escape")
    assert page.is_hidden("#medida")
    antes = page.eval_on_selector("#imgB", "e=>e.style.transform")
    page.mouse.move(x + 0.16 * w, y + 0.44 * h)
    page.mouse.down()
    page.mouse.move(x + 0.24 * w, y + 0.38 * h, steps=4)
    page.mouse.up()
    depois = page.eval_on_selector("#imgB", "e=>e.style.transform")
    assert antes != depois
    page.mouse.wheel(0, -150)
    page.wait_for_function("s=>document.querySelector('#imgB').style.transform!==s", arg=depois)
    page.click("#toda")
    assert page.input_value("#fotoB") == "7"
    page.click("#voltar")
    assert page.input_value("#fotoB") == "21"
    page.keyboard.press("Shift+ArrowLeft")
    assert page.input_value("#corte") == "760"
    page.click("#repor")
    page.click("#ajuda")
    assert page.is_visible("#instrucoes")
    page.keyboard.press("Escape")
    page.evaluate("location.hash='T1_BLACK'")
    page.wait_for_function("()=>document.querySelector('#titulo').textContent.includes('T1_BLACK')")
    page.click("#repor")


def toque(page):
    caixa = page.locator("#vista").bounding_box()
    x, y, w, h = [caixa[k] for k in ("x", "y", "width", "height")]
    sessao = page.context.new_cdp_session(page)

    def dedos(tipo, *pontos):
        sessao.send(
            "Input.dispatchTouchEvent",
            {
                "type": tipo,
                "touchPoints": [
                    {"x": x + w * u, "y": y + h * v, "id": i + 1} for i, (u, v) in enumerate(pontos)
                ],
            },
        )

    dedos("touchStart", (0.52, 0.45))
    dedos("touchMove", (0.7, 0.45))
    dedos("touchEnd")
    assert abs(int(page.input_value("#corte")) - 700) <= 5

    def escala():
        return page.eval_on_selector("#imgB", "el=>new DOMMatrix(el.style.transform).m11")

    a = escala()
    dedos("touchStart", (0.3, 0.4), (0.5, 0.4))
    dedos("touchMove", (0.2, 0.4), (0.6, 0.4))
    dedos("touchEnd")
    assert abs(escala() / a) > 1.8
    page.locator("#repor").tap()
    page.locator("#abrirMicro").tap()
    page.eval_on_selector("#ampliada", "im=>im.decode()")
    garantir_layout(page)
    page.locator("#micro .fechar").tap()
    page.locator("#letras button").nth(7).tap()
    assert page.url.endswith("#H")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--canal", default="chrome")
    p.add_argument("--previa", action="store_true", help="Atualizar a captura usada no guia")
    args = p.parse_args()
    PASTA.mkdir(parents=True, exist_ok=True)
    repetir()
    erros, solicitacoes = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.canal, headless=True, args=["--disable-webgl"])
        c = browser.new_context(
            offline=True, viewport={"width": 1440, "height": 920}, reduced_motion="reduce"
        )
        page = abrir(c, erros, solicitacoes)
        garantir_layout(page)
        if args.previa:
            page.mouse.move(1, 1)
            page.screenshot(path=DIR / "previa.jpg", quality=92)
        total = projecao(page)
        navegar(page)
        interacoes(page)
        for w, h in [(1280, 720), (1024, 768), (841, 715), (768, 1024), (690, 890), (412, 885), (320, 650)]:
            page.set_viewport_size({"width": w, "height": h})
            garantir_layout(page)
        c.close()
        for w, h in [(390, 844), (320, 678)]:
            c = browser.new_context(
                offline=True,
                viewport={"width": w, "height": h},
                has_touch=True,
                is_mobile=True,
                device_scale_factor=2,
                reduced_motion="reduce",
            )
            page = abrir(c, erros, solicitacoes)
            garantir_layout(page)
            toque(page)
            c.close()
        browser.close()
    assert not erros and not solicitacoes, (erros, solicitacoes)
    print(
        f"16 fotos · {total} centros projetados · 14 micrografias · 10 telas · mouse e toque · sem HTTP e sem WebGL"
    )


if __name__ == "__main__":
    main()
