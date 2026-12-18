"""Títulos e descrições localizados para o mesmo Short."""

import json

from base import AQUI, CANAL, LANG, REPO, YOUTUBE

TEXTOS = {
    "pt-BR": (
        "22 V ou 54 V? Qual tensão cai no UniFi Dream Router?",
        """Uma câmera PoE liga a visão noturna. Qual das duas saídas da fonte sente o efeito? Faça seu palpite antes de ver as curvas.

Toque no vídeo relacionado abaixo de @tarikdsm para acompanhar os 20 minutos da reconstrução em 3D. A descrição do vídeo completo traz o link clicável do projeto.

Documentário  {filme}
Canal  {canal}
GitHub do projeto  {repo}

A câmera ilustra o aumento de consumo. As curvas vêm de uma simulação da carga total na saída de 54 V da placa 11-03259-07. A resposta da placa real ainda precisa ser medida.

Narração sintética em português do Brasil e inglês. Música e animação originais.

#UniFi #PoE #Eletrônica""",
    ),
    "en": (
        "22 V or 54 V? Which Voltage Dips in the UniFi Dream Router?",
        """A PoE camera switches on night vision. Which power supply output feels it? Make your pick before the traces appear.

Tap the related video below @tarikdsm for the full 20-minute 3D reconstruction. The full video description has a clickable link to the project.

Full video  {filme}
Channel  {canal}
GitHub project  {repo}

The camera illustrates a change in power demand. The plots simulate a step in the total load on the 54 V rail of board 11-03259-07. The physical board still needs testing.

Synthetic narration in English and Brazilian Portuguese. Original music and animation.

#UniFi #PoE #Electronics""",
    ),
    "es": (
        "¿22 V o 54 V? ¿Qué tensión cae en el UniFi Dream Router?",
        """Una cámara PoE activa la visión nocturna. ¿Qué salida de la fuente acusa el cambio? Elige antes de ver las curvas.

Toca el vídeo relacionado debajo de @tarikdsm para ver la reconstrucción en 3D de 20 minutos. En la descripción del vídeo completo encontrarás el enlace al proyecto.

Vídeo completo  {filme}
Canal  {canal}
Proyecto en GitHub  {repo}

La cámara ilustra un aumento del consumo. Las curvas simulan un cambio en la carga total de la salida de 54 V de la placa 11-03259-07. Falta medir la respuesta de la placa real.

Narración sintética en inglés y portugués de Brasil. Música y animación originales.

#UniFi #PoE #Electrónica""",
    ),
    "zh-Hans": (
        "22 伏还是 54 伏？UniFi Dream Router 的哪一路电压会下降？",
        """PoE 摄像头开启夜视模式时，电源的哪一路输出会受影响？先猜一猜，再看波形。

点击 @tarikdsm 下方的关联视频，观看 20 分钟的三维重建与电路解析。完整版视频的简介中有可点击的项目链接。

完整视频  {filme}
频道  {canal}
GitHub 项目  {repo}

摄像头用来说明耗电量的变化。曲线来自仿真，模拟了 11-03259-07 电源板上 54 伏输出端总负载突然增加时的情况。实际电路板的响应还有待测量。

英语和巴西葡萄牙语合成配音，原创音乐和动画。

#UniFi #PoE #电源""",
    ),
    "ko": (
        "22V일까, 54V일까? UniFi Dream Router에서 어느 쪽 전압이 떨어질까?",
        """PoE 카메라가 야간 모드로 전환되면 전원 공급 장치의 어느 쪽 출력이 영향을 받을까요? 그래프가 나오기 전에 맞혀 보세요.

@tarikdsm 아래의 관련 동영상을 누르면 전원 회로를 3D로 재구성한 20분짜리 영상을 볼 수 있습니다. 전체 영상 설명란에 프로젝트로 바로 가는 링크가 있습니다.

전체 영상  {filme}
채널  {canal}
GitHub 프로젝트  {repo}

카메라는 전력 소비가 늘어나는 상황을 설명하기 위한 예입니다. 그래프는 11-03259-07 보드의 54V 출력에 걸리는 전체 부하를 늘린 시뮬레이션 결과입니다. 실제 보드의 응답은 아직 측정하지 않았습니다.

영어와 브라질 포르투갈어 합성 음성을 사용했습니다. 음악과 애니메이션은 직접 제작했습니다.

#UniFi #PoE #전원공급장치""",
    ),
}
TAGS = [
    "UniFi Dream Router",
    "Ubiquiti",
    "UDR",
    "Power over Ethernet",
    "PoE camera",
    "power supply",
    "boost converter",
    "flyback",
    "LM5121",
    "reverse engineering",
    "electronics",
    "fonte chaveada",
    "engenharia reversa",
    "câmera PoE",
    "circuit simulation",
]


def principal():
    tabela = {}
    for lg in LANG:
        title, template = TEXTOS[lg]
        desc = template.format(filme=YOUTUBE, canal=CANAL, repo=REPO)
        assert (
            len(title) < 100
            and len(desc) < 5000
            and "<" not in desc
            and ">" not in desc
        )
        assert all(s in desc for s in (YOUTUBE, REPO, CANAL, "@tarikdsm"))
        tabela[lg] = {"title": title, "description": desc}
    assert len(", ".join(TAGS)) < 450
    info = {
        "video": YOUTUBE,
        "canal": CANAL,
        "projeto": REPO,
        "tags": TAGS,
        "idiomas": tabela,
    }
    (AQUI / "youtube.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    principal()
