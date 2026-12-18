"""Textos localizados e capítulos para o Studio. Não usa as credenciais do canal."""

from __future__ import annotations

from entrega import capitulos
from texto import BASE, FPS, LANG

REPO = "https://github.com/tarikdsm/Placa_potencia_DM"
INSPECAO = REPO + "/releases/download/placa-09/Inspecao_UDR.html"
ENSAIOS = REPO + "/tree/main/revisao09/simulacao"
FOTOS = REPO + "/tree/main/fotos/originais"
FILME = REPO + "/tree/main/documentario"
YOUTUBE = BASE / "youtube"

TITULOS = {
    "pt-BR": [
        "Como a fonte do UniFi Dream Router gera 54 V para PoE?",
        "Por dentro da fonte do UniFi Dream Router | Engenharia reversa em 3D",
        "4 espiras, duas saídas. De onde vêm os 54 V do Dream Router?",
    ],
    "en": [
        "Inside the UniFi Dream Router Power Supply | 22 V to 54 V for PoE",
        "How Does the UniFi Dream Router Make 54 V for PoE?",
        "4 Turns, Two Outputs. Where Does the Dream Router Get 54 V?",
    ],
    "es": [
        "¿Cómo genera 54 V para PoE la fuente del UniFi Dream Router?",
        "Por dentro de la fuente del UniFi Dream Router | Ingeniería inversa en 3D",
        "4 vueltas y dos salidas. ¿De dónde salen los 54 V del Dream Router?",
    ],
    "zh-Hans": [
        "UniFi Dream Router 的 PoE 供电为什么有 54 伏？",
        "拆解 UniFi Dream Router 电源，三维还原电路与工作原理",
        "一个四匝绕组，两路输出。Dream Router 的 54 伏从哪儿来？",
    ],
    "ko": [
        "UniFi Dream Router는 PoE용 54V를 어떻게 만들까?",
        "UniFi Dream Router 전원 공급 장치의 내부 구조와 원리 | 3D 분해",
        "권선은 네 바퀴, 출력은 두 개. Dream Router의 54V는 어디서 나올까?",
    ],
}

DESCRICOES = {
    "pt-BR": """Na fonte do UniFi Dream Router (UDR) da Ubiquiti, um conector diz 22 V. O outro diz 54 V. Como explicar os dois se o secundário de potência tem só quatro espiras?

Reconstruímos a placa 11-03259-07 em 3D a partir de fotos, vídeos e micrografias. Acompanhe a montagem, veja o transformador ATQ27-455 por dentro e siga a energia do flyback até o elevador síncrono com LM5121. No fim, simulamos um aumento de carga na saída de 54 V. Qual das duas tensões cai?

Para explorar a placa
{links}

Capítulos
{capitulos}

Você reconhece o uP9307PSAA em U4? Se conhecer a ficha técnica, deixe nos comentários o título e a página da pinagem. Os pinos 4, 9 e 10 continuam em aberto.

Estudo independente. As ligações propostas e os resultados de simulação ainda precisam de verificação na placa real. A rede elétrica é perigosa e os capacitores podem reter carga. Esta demonstração é virtual. Mantenha a placa desligada e não toque nos terminais.

Narração sintética em português do Brasil e inglês. Trilha original e animações criadas para o projeto. Legendas em português, inglês, espanhol, chinês simplificado e coreano.

#UniFi #Eletrônica #PoE""",
    "en": """The power supply inside Ubiquiti’s UniFi Dream Router (UDR) has two outputs, 22 V and 54 V. How can one secondary winding with just four turns of wire feed both?

We reconstructed board 11-03259-07 in 3D using photos, video and microscope images. Watch the board come together, see how the ATQ27-455 transformer is wound, and follow the power from the flyback to the LM5121 synchronous boost stage. Then we increase the load on the 54 V rail. Which voltage dips?

Explore the board
{links}

Chapters
{capitulos}

Do you recognize the uP9307PSAA at U4? If you have a data sheet, please share its title and the page with the pinout. Pins 4, 9 and 10 are still open questions.

Independent reconstruction. The proposed connections and simulation results still need hardware verification. Mains voltage is dangerous and capacitors can hold a charge. This demonstration is virtual. Leave the board unpowered and keep clear of the terminals.

Synthetic narration in English and Brazilian Portuguese. Original score and animation made for this project. Subtitles in English, Portuguese, Spanish, Simplified Chinese and Korean.

#UniFi #Electronics #PoE""",
    "es": """En la fuente del UniFi Dream Router (UDR) de Ubiquiti, un conector indica 22 V y el otro, 54 V. ¿Cómo pueden alimentarse los dos desde un solo devanado secundario de potencia de cuatro vueltas?

Reconstruimos la placa 11-03259-07 en 3D a partir de fotos, vídeos y micrografías. Verás cómo se monta, cómo se bobina el transformador ATQ27-455 y cómo pasa la energía del flyback al elevador síncrono con LM5121. Al final aumentamos la carga simulada en la salida de 54 V. ¿Qué tensión bajará?

Explora la placa
{links}

Capítulos
{capitulos}

¿Reconoces el uP9307PSAA de U4? Si conoces su ficha técnica, indica en los comentarios el título y la página que identifica los pines. Las conexiones de los pines 4, 9 y 10 siguen sin aclararse.

Estudio independiente. Falta comprobar las conexiones propuestas y los resultados de las simulaciones en el circuito real. La tensión de red es peligrosa y los condensadores pueden conservar carga. Esta demostración es virtual. No alimentes la placa ni toques los terminales.

Narración sintética en inglés y portugués de Brasil. Música y animaciones originales del proyecto. Subtítulos en español, inglés, portugués, chino simplificado y coreano.

#UniFi #Electrónica #PoE""",
    "zh-Hans": """在 Ubiquiti UniFi Dream Router（UDR）的电源板上，一个接头标着 22 伏，另一个标着 54 伏。功率次级绕组只有四匝，怎么能同时给两路输出供电？

我们利用照片、视频和显微图像，在三维模型中还原了编号为 11-03259-07 的电源板。从元件装配、ATQ27-455 变压器的绕制，到反激电路和采用 LM5121 的同步升压电路，逐段追踪能量的传递。最后，我们在仿真中突然增加 54 伏输出端的负载。哪一路电压会下降？

探索电源板
{links}

章节
{capitulos}

你认识 U4 上标着的 uP9307PSAA 吗？如果知道它的数据手册，请在评论区留下资料名称和引脚定义所在的页码。第 4、9、10 脚的连接仍有待确认。

本片为独立研究。推测的连接和仿真结果仍需实物验证。市电有危险，电容器断电后也可能带电。片中演示均为虚拟演示。请勿给电路板通电或触碰端子。

提供英语和巴西葡萄牙语合成配音。配乐和动画为本项目原创。字幕语言包括简体中文、英语、葡萄牙语、西班牙语和韩语。

#UniFi #电源 #PoE""",
    "ko": """Ubiquiti UniFi Dream Router(UDR)의 전원 공급 장치에는 22V 커넥터와 54V 커넥터가 있습니다. 전력을 전달하는 2차 권선은 네 바퀴뿐인데 어떻게 두 가지 전압을 만들까요?

사진과 영상, 현미경 사진을 바탕으로 11-03259-07 기판을 3D로 재구성했습니다. 부품을 실장하는 과정과 ATQ27-455 변압기의 권선 구조를 살펴보고, 플라이백에서 LM5121 동기식 승압 회로까지 전력이 전달되는 경로를 따라갑니다. 마지막에는 시뮬레이션에서 54V 출력의 부하를 갑자기 높입니다. 어느 쪽 전압이 떨어질까요?

기판 살펴보기
{links}

챕터
{capitulos}

U4에 표시된 uP9307PSAA를 아시나요? 데이터시트가 있다면 자료명과 핀 배열이 나오는 페이지를 댓글로 알려 주세요. 4번, 9번, 10번 핀의 연결은 아직 확인되지 않았습니다.

독립적으로 진행한 분석입니다. 추정한 연결과 시뮬레이션 결과는 실물 검증이 필요합니다. 상용 전원은 위험하며 플러그를 뽑은 뒤에도 커패시터에 전하가 남을 수 있습니다. 모든 시연은 가상으로 진행했습니다. 기판에 전원을 연결하거나 단자를 만지지 마세요.

영어와 브라질 포르투갈어 합성 음성 해설을 제공합니다. 음악과 애니메이션은 이 프로젝트를 위해 제작했습니다. 한국어, 영어, 포르투갈어, 스페인어, 중국어 간체 자막이 있습니다.

#UniFi #전원공급장치 #PoE""",
}

RECURSOS = {
    "pt-BR": [
        "Projeto no GitHub",
        "Modelo 3D interativo para baixar",
        "Fotos da placa",
        "Curvas e circuitos simulados",
        "Fontes e transcrições",
    ],
    "en": [
        "Project on GitHub",
        "Download the interactive 3D model",
        "Board photos",
        "Simulation plots and circuits",
        "Sources and transcripts",
    ],
    "es": [
        "Proyecto en GitHub",
        "Descarga el modelo 3D interactivo",
        "Fotos de la placa",
        "Gráficas y circuitos simulados",
        "Fuentes y transcripciones",
    ],
    "zh-Hans": [
        "GitHub 项目",
        "下载三维交互模型",
        "电路板照片",
        "仿真曲线和电路",
        "参考资料和解说词",
    ],
    "ko": [
        "GitHub 프로젝트",
        "인터랙티브 3D 모델 다운로드",
        "기판 사진",
        "시뮬레이션 파형 및 회로",
        "참고 자료 및 대본",
    ],
}
COMENTARIOS = {
    "pt-BR": "Antes de chegar ao teste em {teste}, qual foi o seu palpite para a queda de tensão? Se você reconheceu o uP9307PSAA em {u4}, uma referência com a pinagem ajudaria a completar o esquema.",
    "en": "Before the test at {teste}, which rail did you think would dip? If you recognize the uP9307PSAA at {u4}, a reference showing the pinout would help complete the schematic.",
    "es": "Antes de la prueba de {teste}, ¿qué salida pensabas que iba a bajar? Si conoces el uP9307PSAA de {u4}, una referencia con la distribución de pines ayudaría a completar el esquema.",
    "zh-Hans": "看到 {teste} 的测试之前，你猜哪一路电压会下降？如果你认识 {u4} 出现的 uP9307PSAA，欢迎提供引脚资料，帮助我们补全电路图。",
    "ko": "{teste}의 실험을 보기 전에는 어느 쪽 전압이 떨어질 거라고 생각하셨나요? {u4}에 나오는 uP9307PSAA의 핀 배열 자료를 아신다면 회로도를 완성하는 데 도움이 됩니다.",
}

CHAMADA = {
    "pt-BR": (
        "Quatro espiras, duas saídas. Como o Dream Router chega a 54 V?",
        "O bloco cinza é a pista. Um indutor e duas chaves explicam o salto de 22 para 54 V na nossa reconstrução da fonte. No vídeo completo, aumentamos a carga e acompanhamos as duas saídas no simulador.\n\n#UniFi #Eletrônica #PoE",
    ),
    "en": (
        "Four turns, two outputs. How does the Dream Router get 54 V?",
        "The clue is that gray block. An inductor and two switches explain the jump from 22 to 54 V in our 3D reconstruction. In the full video, we increase the load and track both outputs in a simulation.\n\n#UniFi #Electronics #PoE",
    ),
    "es": (
        "Cuatro vueltas, dos salidas. ¿Cómo consigue el Dream Router los 54 V?",
        "La pista está en el bloque gris. En nuestra reconstrucción, un inductor y dos interruptores explican el salto de 22 a 54 V. En el vídeo completo aumentamos la carga y seguimos las dos salidas en el simulador.\n\n#UniFi #Electrónica #PoE",
    ),
    "zh-Hans": (
        "一个四匝绕组，两路输出。Dream Router 如何得到 54 伏？",
        "线索就在灰色方块里。在三维重建的电路中，一个电感和两个开关就能把 22 伏升到 54 伏。完整版视频通过仿真展示了负载突然增加时两路输出电压的变化。\n\n#UniFi #电源 #PoE",
    ),
    "ko": (
        "권선은 네 바퀴, 출력은 두 개. Dream Router는 어떻게 54V를 만들까?",
        "회색 부품에 단서가 있습니다. 3D로 재구성한 회로에서는 인덕터 한 개와 스위치 두 개로 22V를 54V로 높입니다. 전체 영상에서는 부하가 갑자기 커질 때 두 출력의 전압이 어떻게 변하는지 시뮬레이션으로 살펴봅니다.\n\n#UniFi #전자회로 #PoE",
    ),
}


def marca(frame):
    s = frame // FPS
    return f"{s // 60:02d}:{s % 60:02d}"


def montar():
    from entrega import PLANO

    caps = capitulos()
    assert caps[0][0] == 0 and all((b - a) >= 10 * FPS for a, b, _ in caps)
    for lg in LANG:
        path = YOUTUBE / lg
        path.mkdir(parents=True, exist_ok=True)
        chapters = "\n".join(f"{marca(a)} {t[lg]}" for a, b, t in caps)
        links = "\n".join(
            text + "  " + url
            for text, url in zip(
                RECURSOS[lg], [REPO, INSPECAO, FOTOS, ENSAIOS, FILME], strict=True
            )
        )
        desc = DESCRICOES[lg].format(capitulos=chapters, links=links)
        assert len(desc) < 5000 and all(len(x) <= 100 for x in TITULOS[lg])
        assert not any(x in desc for x in ["<", ">"])
        (path / "descricao.txt").write_text(desc + "\n")
        (path / "titulos.txt").write_text("\n".join(TITULOS[lg]) + "\n")
        time = {s["key"]: marca(s["a"]) for s in PLANO}
        (path / "comentario.txt").write_text(
            COMENTARIOS[lg].format(teste=time["voltar"], u4=time["desafio"]) + "\n"
        )
        short, copy = CHAMADA[lg]
        assert len(short) <= 100 and len(copy) <= 5000
        (path / "short.txt").write_text(short + "\n\n" + copy + "\n")
        print(lg, len(desc), len(TITULOS[lg][0]), "caracteres")


if __name__ == "__main__":
    montar()
