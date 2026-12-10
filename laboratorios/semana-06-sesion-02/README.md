# Juan Diego Cadena, 329220

# Semana 6, Sesión 2: Procesamiento en tiempo real: ¿lo necesita el proyecto?

> Objetivo de la sesión: decidir si tu proyecto necesita procesamiento en tiempo real, y producir/consumir un flujo simple de eventos con una herramienta de streaming.

**Lectura previa de esta sesión:** ["Introduction to Streaming for Data Scientists"](https://huyenchip.com/2022/08/03/stream-processing-for-data-scientists.html), Chip Huyen.

**Referencia de esta sesión:** ["Batch or Stream? The Eternal Data Processing Dilemma" (Towards Data Science)](https://towardsdatascience.com/batch-or-stream-the-ethernal-data-processing-dilemma/). Este laboratorio usa Redpanda en vez de Apache Kafka con Zookeeper: un solo binario que habla el mismo protocolo de red que Kafka, así que cualquier cliente de Kafka (incluida la librería de Python de este laboratorio) se conecta sin cambios. Es el mismo criterio que ya usó este curso con DuckDB en vez de BigQuery (Semana 5): la herramienta real de la industria es la referencia, y el laboratorio usa la alternativa más simple de levantar en una sola laptop sin perder compatibilidad de protocolo. La misma edición de Data Engineering Zoomcamp que ya sirve de referencia a este curso usa Redpanda en su propio módulo de streaming.

## Requisitos antes de esta sesión

1. **Docker y Docker Compose**, los mismos de la Semana 3.
2. **El cliente de Python para Kafka (`kafka-python`):** ya viene en el Codespace. En tu laptop, instálalo con `pip install -r requirements.txt` desde la raíz del repositorio.
3. Levanta Redpanda desde este laboratorio:
   ```
   docker compose up -d
   ```
   El archivo [`starter/docker-compose.yml`](./starter/docker-compose.yml) levanta un solo broker de Redpanda, escuchando en el puerto `9092`, el mismo puerto estándar de Kafka. Verifica que el contenedor arrancó con `docker compose ps`.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué gana un sistema al procesar eventos uno por uno o en microlotes, frente a esperar y procesarlos todos juntos?**

Se puede reaccionar con baja latencia y mantener indicadores actualizados sin esperar el cierre del lote.

**El artículo advierte que streaming no es gratis: agrega complejidad operativa real. ¿Qué tipo de complejidad menciona, comparado con un job de batch?**

Hay que gestionar offsets, tiempo de evento, estado, retrasos, fallos y deduplicación. Un evento tardío o repetido requiere una regla explícita.

## Caso de apertura

Un compañero de clase construye un sistema de recomendación de productos y quiere que se actualice apenas un cliente hace clic en algo. Otro construye un modelo que predice el precio de una casa a partir de datos que se publican una vez al mes. ¿Cuál de los dos proyectos se beneficia de procesar los datos en tiempo real, y cuál no gana nada haciéndolo?

La recomendación puede reaccionar a clics recientes. El precio de vivienda tiene entradas mensuales, así que un lote según su fecha de publicación es suficiente.

## Ejercicio 1: producir y consumir pedidos

Archivos: [`starter/ejercicio1_productor.py`](./starter/ejercicio1_productor.py), que arma 10 pedidos, y [`starter/ejercicio1_consumidor.py`](./starter/ejercicio1_consumidor.py), que los lee del tópico `pedidos` y los cuenta por categoría. Los dos ya corren contra Redpanda, pero tienen 4 `TODO` entre los dos. Córrelos en orden antes de tocar nada:

```
cd laboratorios/semana-06-sesion-02/starter
python3 ejercicio1_productor.py
python3 ejercicio1_consumidor.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** el productor imprimió los 10 eventos y el consumidor no recibió ninguno. ¿Qué le falta al productor?

Falta enviar cada mensaje al tópico con `send()` y comprobar el envío antes de cerrar.

**Respuesta 2 (TODO 2):** con el TODO 1 resuelto, el consumidor sigue sin recibir nada si lo corres después del productor, pero sí los recibe si ya estaba corriendo cuando el productor publicó. ¿Por qué?

Con la política `latest` el consumidor arranca al final cuando no tiene un offset previo y solo ve llegadas posteriores. Para reproducir el ejemplo uso `earliest`.

**Respuesta 3 (TODO 3):** ahora el consumidor imprime `b'{"id_pedido": 1, ...}'`. ¿Qué dos pasos de `serializar_evento` tiene que deshacer `deserializar_evento`, y en qué orden?

Primero decodifico UTF-8 a texto. Después interpreto ese texto como JSON y obtengo el diccionario.

**Respuesta 4 (TODO 4):** si corres el consumidor una segunda vez, ¿vuelve a mostrar los 10 eventos? Y si corres el productor otra vez, ¿el tópico queda con 10 o con 20?

Con el consumidor de la práctica, sin grupo persistente y en `earliest`, sí vuelve a leer los 10. Repetir el productor agrega otros 10 al tópico.

**Lo que confirmó la salida, TODO por TODO:**

Redpanda entregó los 10 pedidos: 4 hogar, 3 ropa y 3 electrónica. El segundo ejercicio recibió ocho lecturas y todas las comprobaciones dieron OK.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Las opciones del voto no están incluidas.

**Tu razonamiento:**

Dos consumidores independientes pueden leer los mismos mensajes. Un grupo consumidor distribuye particiones y conserva progreso.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

El contraste de votos se completa en la actividad de clase.

## Ejercicio 2: alertas de temperatura

Solo o en pareja. Archivos: [`starter/ejercicio2_productor.py`](./starter/ejercicio2_productor.py), que arma 8 lecturas de tres sensores, y [`starter/ejercicio2_consumidor.py`](./starter/ejercicio2_consumidor.py), que las lee del tópico `lecturas`. Son los mismos cuatro pasos del Ejercicio 1, más uno nuevo (TODO 5): una alerta cuando la temperatura pasa de 30 grados. Al final, el consumidor imprime una comprobación por TODO: complétalos hasta que todas digan `OK`.

```
python3 ejercicio2_productor.py
python3 ejercicio2_consumidor.py
```

**Respuesta 1:** ¿cuántas alertas aparecieron, de qué sensor, y en qué momento las imprimió el consumidor: al final, o a medida que llegaba cada lectura?

Dos alertas del sensor `techo`, de 31,5 y 33,0 °C. Se imprimieron a medida que llegó cada lectura.

**Respuesta 2:** si el productor corriera todo el día enviando una lectura por minuto, ¿en qué cambiaría tu consumidor? ¿Seguiría teniendo sentido `consumer_timeout_ms`?

En un servicio continuo quitaría el timeout corto de demostración, aplicaría apagado ordenado y registraría offsets y estado.

**Si terminas antes:** abre dos terminales y corre el consumidor del Ejercicio 2 en las dos al mismo tiempo, y después el productor. ¿Las dos reciben las 8 lecturas, o se las reparten? Compáralo con tu voto del ConcepTest.

Sin grupo común ambas instancias leen todo el tópico. Con el mismo grupo se reparten las particiones disponibles. Si solo hay una partición, una queda sin asignación.

## Ejercicio 3: tu propio proyecto, ¿streaming o batch?

Aplica las dos preguntas que decidieron el caso de apertura a tu propio proyecto, y produce/consume al menos un evento representativo de tu proyecto con Redpanda. Parte de la plantilla [`plantilla-kafka/`](./plantilla-kafka/), que trae los `TODO` marcados en `productor.py` y `consumidor.py` en vez del código en blanco: copia los dos archivos a `psets/proyecto/procesamiento/` y complétalos ahí.

### Paso 1: responde las dos preguntas de decisión para tu proyecto (5 minutos)

¿La decisión que tu proyecto habilita pierde valor si se toma con datos de hace una hora, un día o una semana? ¿Los datos de tu proyecto llegan de forma continua e impredecible, o en bloques ya definidos?

Batch diario. La planificación a t+3 pierde valor si el lote falta un día completo y puede usar la agregación cerrada cada noche. Una alerta operativa en tiempo real sería otro producto, con otra fuente.

### Paso 2: escribe tu productor (7 minutos)

Reemplaza el tópico y los eventos de ejemplo por al menos un evento representativo de tu propio proyecto.

Publiqué en `ecu911-volumen-diario` un cierre de Cuenca, clave `0101/2026-04-01`, con 445 emergencias. [Productor](../../psets/proyecto/procesamiento/productor.py).

### Paso 3: escribe tu consumidor y confirma que recibe lo publicado (8 minutos)

El consumidor recibió ese evento y reportó un cantón-día distinto. En Windows Python 3.12 probé con `kafka-python==2.2.15`; el entorno 3.11 del curso conserva su versión fijada. [Consumidor](../../psets/proyecto/procesamiento/consumidor.py).

## Al terminar

Apaga Redpanda desde `starter/`:

```
docker compose down
```

Este broker no tiene volumen: al apagarlo se pierden los tópicos y los mensajes que produjiste. Para el laboratorio integrador de la Semana 7 no los necesitas; si tu proyecto usa streaming, lo vuelves a levantar con `docker compose up -d` y tu productor genera los eventos otra vez.

## Antes de la próxima sesión

Ya decidiste si tu proyecto necesita streaming, y produjiste/consumiste tu primer flujo de eventos.

Pregunta: llevas cuatro semanas construyendo piezas sueltas del pipeline de tu proyecto (contenedor, infraestructura, orquestación, calidad, warehouse, modelado, batch, streaming). ¿Qué falta para que todas esas piezas corran juntas, de principio a fin, sin que tengas que ejecutarlas una por una a mano?

Falta ordenar dependencias, acordar qué archivo entrega cada etapa y definir cuándo se vuelve a ejecutar sin duplicar resultados. El orquestador conserva estado y evidencia.
