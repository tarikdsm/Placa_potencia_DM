# Montagem mecânica da fonte UDR em STEP

**[Baixar o STEP comprimido e este guia](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Placa_UDR_09.step.zip)** · [Arquivo STEP](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/3d/Placa_UDR_09.step) · [Inspeção no navegador](https://github.com/tarikdsm/Placa_potencia_DM/releases/download/placa-09/Inspecao_UDR.html)

A montagem AP214 reúne 1.270 sólidos em 110 grupos principais. Ela permite examinar cortes e medir o próprio modelo. As dimensões foram estimadas a partir das fotos e das fichas do transformador, dos capacitores de classe X2 e do candidato para XQ1. Não há levantamento metrológico, tolerâncias de produção ou análise das distâncias de isolamento. A montagem serve para estudo visual. Não a utilize para fabricação, montagem em um gabinete ou energização.

## Onde procurar no FreeCAD

Extraia `Placa_UDR_09.step` e abra-o mantendo a hierarquia da montagem. O comando `./dm mecanica` abre a cópia do repositório. Selecione um grupo na árvore e use a barra de espaço para ocultá-lo ou exibi-lo.

| Grupo | Conteúdo |
|---|---|
| `PCI` | Laminado, furos, vias, ilhas, trilhas, zonas de cobre preenchidas, máscaras e serigrafias importados do KiCad. As camadas gráficas do KiCad são superfícies. |
| `T1` | Núcleo, carretel, pinos, condutores, enrolamentos helicoidais, fita e folha com fenda. A ficha orientou as contagens e a sequência. A forma interna é ilustrativa. |
| `XQ1` e `XG1` | Corpo TO-262 do provável [HCI70R600](https://www.semihow.com/admin/product2/down.php?prdcode=2401120082&no=1#page=7) e resina em grupos separados. A altura montada e as posições das ilhas ocultas são estimadas. |
| `C23` e `XC5` | Volumes baseados nas [dimensões MPX2](https://datasheet.datasheetarchive.com/originals/crawler/europtronic.com/9397513deee6a11db9c4964979c6d17c.pdf#page=4) para os dois passos observados. As pernas são aproximações. |
| `PQ9`, `PQ16` e `PQ17` | Oito contatos com passo de 1,27 mm. A superfície inferior dos [dois candidatos H8](https://github.com/tarikdsm/Placa_potencia_DM/tree/placa-09/revisao09#quais-são-os-três-mosfets-do-elevador) orientou a extensão do dreno. O cobre sob as peças não foi fotografado. |
| Demais referências | Uma montagem para cada componente com corpo. Os locais vazios ou de montagem duvidosa têm apenas as ilhas do PCB. |
| `Soldas` e `Fixacao` | Volumes simplificados dos filetes e pontos de fixação. |

A origem XY é o centro do retângulo envolvente da placa, sem os chicotes. O eixo X cresce para a direita da foto 01 e Y para cima. Para converter o inventário em coordenadas STEP, aplique `X = x − 50` e `Y = 37,5 − y` em milímetros. A referência dos corpos é Z = 0 na frente e −1,6 mm no verso. O meio do laminado está em Z = −0,8 mm.

| Extremos do modelo digital | X | Y | Z |
|---|---:|---:|---:|
| Mínimo com os chicotes parciais, em mm | −50 | −37,5 | −5,919 |
| Máximo com os chicotes parciais, em mm | 78,864 | 48,447 | 25 |

A base ocupa 100 × 75 mm. O volume total depende da curva arbitrada para cada chicote. As inscrições nas peças e a trama fina dos cabos ficam no GLB e na cena Blender. A resina e os filetes de adesivo usam contornos simplificados no STEP.

## Regeneração e conferência

Os scripts [mecanica.py](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/modelo/mecanica.py) e [componentes.py](https://github.com/tarikdsm/Placa_potencia_DM/blob/placa-09/revisao09/modelo/componentes.py) compartilham a posição, o encapsulamento e as curvas com a reconstrução visual. O KiCad exporta a placa. O CadQuery 2.8.0 e o Open CASCADE constroem os sólidos das peças.

```bash
./dm step --conferir
./dm step
./dm step --cache
./dm step --conferir --pacote
```

A primeira linha abre o STEP sem o substituir. A segunda reconstrói e valida a montagem e o ZIP. A terceira permite reutilizar o STEP intermediário quando a placa e as opções de exportação são idênticas. A última refaz o pacote com o guia. O relatório local fica em `.local/r09/step/relatorio.json`.

A verificação lê a montagem exportada, confere os nomes das referências, testa a validade geométrica de cada grupo e compara os seis limites de cada corpo com a caixa envolvente da malha GLB. A maior diferença encontrada nas peças montadas foi 0,047 mm, em J3. Na resina, foi 0,390 mm. Esses números medem a concordância entre representações digitais. Os testes não medem o erro em relação à placa original nem excluem interseções internas entre objetos.
