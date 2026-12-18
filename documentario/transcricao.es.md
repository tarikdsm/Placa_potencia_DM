# Por dentro de la fuente de alimentación del UniFi Dream Router

## 00:00 · ¿De dónde salen los 54 V?

Mira las marcas de estos conectores. 22 V y, justo al lado, 54.

Ahora mira dentro del transformador. El secundario de potencia solo tiene cuatro espiras.

Un devanado. Dos tensiones. ¿De dónde sale la más alta?

Esta es la fuente del UniFi Dream Router. Cabe en la palma de la mano.

Dos puertos del router pueden alimentar otros equipos por el propio cable de red.

Imagina una cámara que enciende sus LED infrarrojos de noche. De pronto necesita más potencia.

¿Cuál de las dos tensiones caerá? Recuerda tu respuesta para la prueba de carga.

Primero montaremos la placa pieza por pieza y seguiremos un pulso de energía hasta la salida.

El desmontaje es virtual. La red eléctrica es peligrosa. Los condensadores pueden retener carga al desenchufar.

No toques los terminales ni conectes la placa. Solo usaremos imágenes y simulaciones.

## 01:02 · Reconstrucción a partir de imágenes

Fíjate en el borde del condensador al moverse la cámara. Parece deslizarse sobre la placa.

Cuanto más alta es la pieza, más parece desplazarse. Es el paralaje.

Combinamos ocho fotos con 59 fotogramas de vídeo. Los orificios de montaje nos sirvieron de referencia.

Al triangular las vistas reconstruimos la cara frontal con más de un millón de puntos de color.

¿Ves los huecos en el metal brillante? Los reflejos cambian de lugar y confunden al algoritmo.

Para fijar la escala supusimos una placa de 100 por 75 mm.

Así, la parte superior de este bloque queda a 14,3 mm. Es más bajo que en el primer dibujo.

Demos la vuelta a la placa. Las soldaduras revelan dónde atraviesan las patillas el laminado.

Alinea dos fotos por los mismos orificios. Reaparece una pista oculta por el reflejo.

Aquí la resina cubre tres terminales. Cambiar de ángulo no revela lo que hay debajo.

A partir de ahora, fíjate en los rótulos. Distinguen las observaciones de las hipótesis.

## 02:08 · Debajo de los componentes

Vamos a montar la placa desde la base. Empezamos con una lámina aislante.

En las caras, el cobre forma pistas estrechas y zonas amplias que distribuyen la corriente.

La capa verde es la máscara antisoldante. En los puntos de soldadura deja el metal al aire.

Aquí vemos una vía en corte. Su pared metalizada puede conectar las dos caras.

Resistencias, diodos y circuitos integrados se apoyan directamente en los puntos de soldadura.

En un montaje típico se aplica pasta de soldar con plantilla. Una máquina coloca las piezas.

En el horno, la aleación se funde y moja los contactos. Al enfriarse forma la unión.

Los pines del transformador atraviesan la placa. La soldadura rodea cada pin por detrás.

Observa el adhesivo junto a las piezas altas. Ayuda a limitar el movimiento.

Aquí quedaron ocho puntos de soldadura libres. Desconocemos la función prevista para U9.

Contamos 106 componentes montados. El orden de montaje en fábrica se desconoce.

## 03:13 · Ruido en la entrada

Sigamos la energía. El router admite de 100 a 240 V de corriente alterna.

Una pista pasa por este fusible. Al microscopio se ve una T antes de los dos amperios.

La T indica acción retardada. Al arrancar, la carga de los condensadores exige un pico de corriente.

El disco amarillo tiene otra función. La inscripción parcial apunta a un varistor.

Está entre las líneas. Ante una sobretensión, conduce más corriente y ayuda a limitar el pico.

Sigue las dos pistas hasta estas bobinas. Comparten un núcleo magnético.

Cuando la corriente va por una y vuelve por la otra, los flujos magnéticos tienden a anularse.

Añade una corriente de ruido en ambos cables en el mismo sentido. Los flujos se suman.

Las bobinas presentan más impedancia a ese ruido. Así funciona una bobina de modo común.

¿Y el ruido entre los dos cables? Ahí intervienen estos dos bloques grises.

Son condensadores X2. El grande indica 0,33 µF. El pequeño, 0,1.

A alta frecuencia ofrecen un camino de baja impedancia para el ruido entre las dos líneas.

Dos resistencias en serie ayudan a descargar el filtro. Los condensadores grandes están después del puente.

## 04:34 · De la red al bus de continua

Encajada entre la bobina y los condensadores hay una pieza negra de cuatro terminales.

Dos pistas llegan al centro. Los extremos van al bus. Todo apunta a un puente rectificador.

Abramos el puente en el esquema. En este semiciclo conducen dos diodos.

Al invertir la entrada conduce el otro par. Mira la flecha en la carga.

Allí la corriente sigue en el mismo sentido. Con 60 Hz aparecen 120 picos por segundo.

¿Qué altura tienen? Los 127 V de la toma son el valor eficaz de la onda senoidal.

Multiplica por la raíz de dos. El pico ideal es de casi 180 V.

En el mayor leemos 68 µF. Según el dueño, el menor es de 33.

Si están en paralelo, como proponemos, suman 101 µF.

Cuando el puente supera la tensión de los condensadores, circula un pulso de recarga.

Entre pulsos, la carga consume esa reserva. Por eso la curva desciende.

Al simular 30 W, la capacidad extra reduce el rizado de 18 a unos 12 V.

A 177 V hay casi 1,6 J almacenados. La energía crece con el cuadrado de la tensión.

## 06:00 · El interruptor del flyback

Ya tenemos una tensión continua alta. ¿Cómo obtenemos 22 V al otro lado?

Una tensión fija en el primario elevaría la corriente hasta saturar el núcleo o activar una protección.

La pista está en esta aleta junto a la cinta amarilla. Miremos al microscopio.

El final del código y la forma de la aleta sugieren un MOSFET de 700 V.

La puerta controla el interruptor. Una tensión suficiente entre puerta y fuente abre el canal.

El arranque es una incógnita. Un diodo y una resistencia podrían alimentar el control.

Esta resistencia de 0,47 Ω podría convertir la corriente del interruptor en una señal de tensión.

Cerramos el interruptor. La corriente del primario sube. El campo magnético almacena energía.

La polaridad del secundario bloquea el diodo. El condensador alimenta la carga.

Al abrir el interruptor se invierte la polaridad. La corriente pasa por el diodo y recarga el condensador.

Aquí la corriente llega a cero antes del próximo pulso. Es el modo de conducción discontinua.

Partiendo de cero, duplicar la corriente de pico cuadruplica la energía con la misma inductancia.

Así funciona el flyback. Elegimos 65 kHz para el cálculo. La frecuencia real se desconoce.

## 07:25 · Cómo se bobina el transformador

Volvamos a la cinta amarilla. Dos líneas nos dan la pista. ATQ27. 455.

La ficha de Semitel muestra esa referencia, los mismos pines y tres cables que salen del cuerpo.

Retiremos la cinta y separemos el núcleo. Los colores distinguen las capas de la reconstrucción.

En el centro está el carrete. Da forma a las bobinas y sujeta los hilos.

El primer devanado tiene dieciséis espiras. Dos hilos en paralelo dan cada vuelta juntos.

Cada hilo mide 0,4 mm de diámetro. La pareja cuenta como una espira por vuelta.

Después del aislamiento, el secundario da solo cuatro vueltas con hilos más gruesos.

Vuelve el primario con quince espiras más, en serie con las primeras dieciséis.

La unión está en el pin cuatro, que es más corto. Por eso parece faltar una soldadura.

El secundario queda entre dos secciones del primario. Así mejora el acoplamiento magnético.

Divide 31 entre cuatro. La relación de espiras es de 7,75 a uno.

Esa relación vincula las tensiones inducidas en cada instante. La salida también depende de los tiempos.

Hay tres espiras auxiliares más. Ayudan a alimentar el controlador del primario.

Con un diodo y un condensador pequeño, el circuito simulado entrega unos 16,5 V.

¿Y los 100 kHz de la ficha? Es la frecuencia usada para medir la inductancia.

## 09:03 · Por qué cambia la tensión del cable negro

Cuenta los cables que salen por arriba. Uno blanco y uno negro. ¿Y este de abajo?

El dueño confirmó las tres soldaduras. La amarilla queda junto al retorno del primario.

La ficha muestra una lámina de cobre de 6 mm con una sola conexión cerca del pin cinco.

La lámina puede desviar ruido entre los devanados. Ese blindaje explicaría el cable amarillo.

Mira la abertura en la lámina. Cerrarla crearía una espira en cortocircuito.

Quedan el blanco y el negro, extremos de las cuatro espiras. En el esquema, el blanco va al positivo.

¿Y el negro? La pista llega a la aleta de D6. Parece que la rectificación está en el retorno.

Los puntos indican qué extremos suben juntos. Tomemos el retorno secundario como cero.

Con el interruptor cerrado, el negro sube a casi 43 V en la simulación a 127 V.

Al abrirlo, el negro baja un poco de cero. Entonces conduce el diodo.

Sigue la corriente por el diodo, el cable negro y las cuatro espiras hasta el blanco.

Aquí la tensión del negro cambia en cada ciclo. El color por sí solo no define la función.

## 10:22 · Un pico casi invisible

Parte del flujo magnético del primario no atraviesa las espiras del secundario.

Representamos ese efecto con una inductancia de fuga. También almacena energía.

En el instante en que se abre el interruptor, esa energía puede causar un pico en el drenador.

Mira este grupo. Un diodo, un condensador y dos resistencias sugieren un circuito limitador.

Durante el pico, el diodo conduce y el condensador se carga. Las resistencias disipan energía en forma de calor.

En las cinco muestras de la ficha, la inductancia de fuga media fue de 3,34 µH.

El límite indicado es 25. Comparemos ambos valores con la misma entrada de 127 V.

Con el interruptor simplificado, el pico en el drenador pasa de 436 a 656 V.

La potencia disipada en las dos resistencias sube de medio vatio a unos 1,7 W.

Al incluir una capacidad que varía con la tensión, el segundo pico se acerca a 695 V.

Sería tentador tomar la diferencia como margen de seguridad. Faltan la referencia exacta y la onda real.

## 11:36 · Lo que oculta una inscripción

Al otro lado de la placa, D6 esconde una trampa. Se lee claramente 10T100.

Encontramos el mismo código en un catálogo. Pero sus terminales están mucho más separados.

En seis fotos, la distancia entre las soldaduras pequeñas ronda los 1,9 mm.

La medida apunta a otra familia de encapsulados. Seguimos sin conocer la tensión máxima.

Al lado, D11 lleva la marca DX. Podría suprimir picos. ¿Cómo probar esa idea?

Primero quitamos esa rama en el simulador y fijamos la entrada en 230 V.

Con pasos de hasta 40 ns, el pico en el cable negro rondó los 90 V.

Al reducir el paso y ajustar la tolerancia, el pico superó los 114 V.

La diferencia se esconde en un instante brevísimo. Un cálculo poco fino puede perder la punta del pulso.

Añadamos un supresor hipotético de 100 V. El pico baja a unos 108 V.

El modelo cambia la conclusión sobre el diodo. Aun así, la salida se mantiene cerca de 22 V.

## 12:47 · La luz que regula los 22 V

¿Cómo sabe el primario cuándo reducir la energía? Mira esta franja sin cobre.

Separa la zona de red de la salida. Cada lado tiene su propia referencia de cero.

El disco azul parece acoplar ambos lados por capacidad. La clase de seguridad es ilegible.

La señal de control puede cruzar la barrera como luz. Observa U8.

En el optoacoplador, un LED ilumina un transistor. La luz modifica la corriente que conduce.

¿Qué regula la luz? Dos resistencias toman una pequeña fracción de la tensión de salida.

El código de U7 encaja con una referencia ajustable de unos 2,5 V.

Si sube la salida, aumenta la corriente del LED. El control reduce la energía de los siguientes pulsos.

Cuando la carga baja la tensión, ocurre lo contrario. Es la realimentación negativa.

Pero ¿de dónde sale la muestra? ¿De antes o de después del inductor L7?

Con divisores distintos, ambas versiones dan casi 22 V. Fíjate en el rizado de la referencia.

El promedio ocultaría la diferencia. Falta descubrir adónde va esta pista.

## 14:02 · Un segundo convertidor

Volvamos al enigma inicial. La línea de 22 V se divide en dos ramas.

Una pasa por el filtro de salida y sigue hacia el conector inclinado.

La otra llega cerca de este circuito integrado. Dale la vuelta a la placa y lee el código.

LM5121. La ficha identifica un controlador elevador síncrono.

Esta segunda etapa explica los 54 V, dentro del rango de alimentación por Ethernet.

La fuente aporta energía. La detección de equipos compatibles con PoE corresponde a los puertos.

En la cara frontal hay tres MOSFET junto al bloque gris. Solo dos llevan la misma marca.

El distinto tiene una función probable. Podría desconectar la entrada del elevador.

Giremos uno en el modelo. El contacto del drenador se extiende bajo el cuerpo.

Ahora mira la pareja. Conduce el interruptor inferior. La corriente aumenta en el inductor.

En ese intervalo, solo los condensadores de salida alimentan la carga de 54 V.

Al abrirse el inferior, la corriente debe continuar. Sube la tensión del nodo y conduce el superior.

La tensión del inductor se suma a la entrada. Así bastan cuatro espiras para las dos ramas.

## 15:22 · Cuatro microsegundos

Hay un instante en que ambos interruptores están abiertos. Es el tiempo muerto.

Si condujeran a la vez, crearían un camino de baja resistencia entre los polos de salida.

¿Cómo accionar el superior si su fuente se mueve? Con un pequeño condensador flotante.

Se carga con el nodo bajo. Luego sube con él y mantiene la puerta por encima de la fuente.

¿Qué fracción del ciclo conduce el interruptor inferior? Supongamos conducción continua y pérdidas nulas.

Al subir la corriente, el inductor recibe 22 V. Al bajar, la tensión se invierte y vale −32 V.

Para que la corriente vuelva a su valor inicial, las dos áreas deben compensarse.

La cuenta es uno menos 22 dividido entre 54. Cerca del 59 % del ciclo.

En la prueba a 250 kHz, cada ciclo dura cuatro microsegundos.

Interpretamos la marca 121 como 120 µH. Es una hipótesis.

Multiplica la tensión por el tiempo de subida y divide por la inductancia.

El rizado previsto es de 0,435 A. La simulación da 0,443.

## 16:38 · Corriente y potencia

¿Cómo detecta esa corriente el controlador? Con estas dos resistencias de igual marcado.

Cada una vale 60 mΩ. En paralelo, la resistencia se reduce a la mitad.

Dos pistas finas llevan la diferencia de tensión a las entradas de medida del controlador.

Por ejemplo, un amperio en 30 mΩ produce 30 mV.

El umbral típico de la ficha es de 75 mV. Eso equivale a dos amperios y medio.

Ojo, la cifra estima el pico en el inductor. La corriente media de salida es mucho menor.

Imagina medio amperio a 54 V. La carga recibe 27 W.

Incluso sin pérdidas, la rama de 22 V debe entregar más de un amperio.

Antes del conector hay otro filtro. Los inductores y condensadores reducen el rizado.

Estas cifras ilustran la conversión. Cada puerto de red tiene su propio límite de potencia.

## 17:42 · ¿Qué salida caerá?

¿Recuerdas la cámara que encendía sus luces? Simulemos un aumento de carga.

Usaremos resistencias para representar la carga total. Los condensadores empiezan cargados.

En la primera rama, 44 Ω. En la segunda, 180.

A los 1,5 ms se añade otra resistencia en paralelo. El valor equivalente baja a 108 Ω.

A 54 V, la corriente solicitada pasa de 0,3 a medio amperio.

Mira la caída. Hasta que reaccione el control, los condensadores deben cubrir la diferencia.

La tensión baja hasta 52,85 V. Ahora mira la otra curva.

Caen las dos. El elevador toma más corriente precisamente de la línea de 22 V.

Los dos controles reaccionan. En los últimos 2 ms los promedios se acercan a sus objetivos.

Repetimos el cálculo en dos simuladores. Los mínimos difieren en menos de un milivoltio.

Con el modelo del fabricante y la entrada fija, el mínimo es similar. La recuperación cambia.

En ese modelo, al arrancar con la salida descargada, la tensión supera los 62 V.

El resultado depende de las condiciones de arranque. Falta medir la respuesta de la placa real.

## 19:06 · La respuesta en un pulso

Volvamos a montar la fuente y sigamos un último pulso. Empezamos en la toma de corriente.

El filtro atenúa el ruido. El puente rectifica. Los condensadores sostienen el bus.

El interruptor crea un campo en el transformador. Al abrirse, la energía llega a las cuatro espiras.

El diodo cierra el retorno. La luz lleva la información en sentido contrario.

Un devanado alimenta ambas ramas. El elevador genera la segunda tensión.

Quedan 13 terminales sin asignar en el esquema, tres de ellos en el controlador del primario.

Si conoces la distribución de pines de U4, ¿qué documento podría confirmar las conexiones?

En la descripción están las fotos, las curvas y el modelo. Ahora te toca explorar la placa.
