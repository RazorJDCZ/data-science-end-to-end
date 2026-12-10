# Juan Diego Cadena, 329220

# Semana 6, Sesión 1: Procesamiento por lotes de datos históricos

> Objetivo de la sesión: procesar los datos históricos de tu proyecto, que no caben en memoria, mediante un job de procesamiento distribuido por lotes.

**Lectura previa de esta sesión:** ["Batch and Streaming in the World of Data Science and Data Engineering"](https://medium.com/capital-one-tech/batch-and-streaming-in-the-world-of-data-science-and-data-engineering-2cc029cdf554), Capital One Tech.

**Referencia de esta sesión:** [Data Engineering Zoomcamp, módulo de batch processing (DataTalksClub)](https://github.com/DataTalksClub/data-engineering-zoomcamp/tree/main/06-batch). Este laboratorio usa Spark en modo local (`local[*]`), sobre los núcleos de tu propia máquina (tu Codespace o tu laptop), sin ningún clúster real: el mismo criterio que ya usó este curso con Docker/Terraform locales (Semana 3), Kestra local (Semana 4) y DuckDB local (Semana 5).

## Requisitos antes de esta sesión

1. **Java 17 y PySpark 3.5.3.** En el Codespace ya vienen instalados. En tu laptop, instala OpenJDK 17 (en Mac, con Homebrew: `brew install openjdk@17`) y después corre `pip install -r requirements.txt` desde la raíz del repositorio, que fija PySpark en la versión 3.5.3 (compatible con Java 8/11/17; la rama 4.x de PySpark exige Java 17 o superior). Verifica con:
   ```
   java -version
   python3 -c "import pyspark; print(pyspark.__version__)"
   ```
2. Ten a mano el archivo histórico real que tu pipeline orquestado de la Semana 4 genera para tu proyecto, y al menos una transformación de pandas que ya escribiste sobre ese archivo en una sesión anterior (Semana 4, Sesión 2, o Semana 5).

**Si ves un error de red al arrancar Spark (`UnknownHostException`) que no te deja ver la salida del programa:** corre el script con la variable de ambiente `SPARK_LOCAL_IP=127.0.0.1` antes del comando, por ejemplo `SPARK_LOCAL_IP=127.0.0.1 python3 mi_job.py`. No es un error de tu código. En el Codespace esta variable ya viene configurada, así que ahí no deberías verlo.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué distingue a un job de procesamiento por lotes (batch) de un job de procesamiento en tiempo real (streaming)?**

Un trabajo batch toma un conjunto acumulado y termina. Streaming mantiene el procesamiento activo a medida que llegan eventos o microlotes.

**El artículo describe el procesamiento distribuido como una forma de repartir el trabajo entre varias máquinas o núcleos. ¿Qué problema resuelve repartir el trabajo, que un solo proceso de pandas no resuelve?**

El motor distribuye datos y cómputo entre particiones. Puede procesar un volumen que excede la memoria de un proceso y evita esperar a una sola máquina.

## Pregunta de apertura

Tu pipeline de la Semana 4 lleva semanas acumulando el histórico de tu proyecto. Un día ese archivo pesa más que la memoria RAM de tu laptop. ¿Qué le pasa exactamente a un script de pandas que intenta leerlo con `pd.read_csv()`, y por qué?

`pd.read_csv()` por defecto materializa el dataset entero y sus representaciones intermedias. Si no caben, el sistema usa memoria virtual, se vuelve muy lento o la carga falla.

## Ejercicio 1: ventas por categoría, con Spark

Archivo: [`starter/ejercicio1_spark.py`](./starter/ejercicio1_spark.py), sobre [`starter/ventas.csv`](./starter/ventas.csv): la misma pregunta de la Semana 5 (monto total por categoría), ahora con la API de DataFrames de Spark. El script ya arranca Spark, lee el archivo e imprime cada paso; faltan 4 `TODO`. Córrelo una vez antes de tocar nada:

```
cd laboratorios/semana-06-sesion-01/starter
python3 ejercicio1_spark.py
```

**Respuesta 1 (TODO 1), antes de ver la solución:** con el filtro escrito, `spark.read.csv(...)` y `.filter(...)` todavía no ejecutan nada. ¿En qué línea del script se lee de verdad el archivo?

Al ejecutar una acción como `count()`, `show()` o la escritura Spark evalúa el plan. `inferSchema=True` puede hacer una lectura previa para inferir tipos.

**Respuesta 2 (TODO 2 y 3):** ¿qué método de la API de Spark esperas que sea el equivalente del `GROUP BY` de SQL que usaste con DuckDB? ¿Cuántas filas tendrá `resumen`?

`groupBy(...).agg(...)` equivale al agrupamiento. Con las tres categorías de ejemplo espero tres filas.

**Respuesta 3 (TODO 4):** cuando `resumen.write.csv(...)` corre, ¿esperas un solo archivo `.csv`, como `df.to_csv()` de pandas, o algo distinto?

Spark escribe un directorio de salida con partes, encabezados y un marcador `_SUCCESS`. No asumiría un único archivo ni un nombre fijo por parte.

**Lo que confirmó la salida, TODO por TODO:**

El filtro, la columna de monto, la agrupación y la escritura quedaron ejecutados con Spark 3.5.9 y Java 17 en Docker. En esta corrida quedó una parte `part-*` con las tres categorías y el marcador `_SUCCESS`. La cantidad de partes puede cambiar con las particiones.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

El repositorio no trae las alternativas del voto.

**Tu razonamiento:**

Las transformaciones preparan un plan. Una acción lo materializa y las particiones determinan el reparto del trabajo.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

El intercambio de opiniones corresponde a la actividad presencial.

## Ejercicio 2: costo de envíos por ciudad

Solo o en pareja. Archivo: [`starter/ejercicio2_envios.py`](./starter/ejercicio2_envios.py), sobre [`starter/envios.csv`](./starter/envios.csv). Son los mismos pasos del Ejercicio 1 sobre otro archivo, más uno nuevo (TODO 5): calcular el mismo total con pandas para confirmar el resultado de Spark. Al final, el script imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

```
python3 ejercicio2_envios.py
```

**Respuesta 1:** ¿qué ciudad tiene el costo total más alto, y cuántos envíos quedaron fuera por no estar entregados?

Guayaquil tuvo el mayor costo, 48,00. Quedaron fuera cuatro envíos no entregados. El costo total de los entregados fue 96,75 en Spark y en pandas. Pasaron las cinco comprobaciones.

**Respuesta 2:** en el TODO 5, pandas leyó el archivo completo en memoria. ¿Por qué tiene sentido verificar contra pandas en este archivo, y por qué no lo harías con el histórico de la pregunta de apertura, el que ya no cabe en la RAM de tu laptop?

El archivo pequeño permite calcular un control independiente y revisar todas las filas. En un historial que no cabe en RAM haría el control por bloques, fechas o agregados de referencia.

**Si terminas antes:** en el Ejercicio 1, `monto_total` de hogar salió `215.23000000000002`. ¿Es un error de Spark? ¿Lo verías también con pandas?

Es redondeo de punto flotante. También se puede observar en pandas. Para dinero exacto usaría centavos enteros o decimales de escala fija.

## Ejercicio 3: reescribe una transformación de tu proyecto como job de Spark

Elige una transformación de pandas que ya escribiste sobre el archivo histórico de tu propio proyecto (una columna calculada, una agregación por categoría), y reescríbela con la API de DataFrames de Spark. Parte de la plantilla [`plantilla-spark/construir_job_spark.py`](./plantilla-spark/construir_job_spark.py), que trae los `TODO` marcados en vez del script en blanco: cópiala a `psets/proyecto/procesamiento/job_spark.py` y complétala ahí.

### Paso 1: lee tu archivo con Spark (5 minutos)

Reemplaza la ruta del archivo histórico real de tu proyecto.

`psets/proyecto/data/processed/emergencias.csv`, con 40.992 filas.

### Paso 2: reescribe tu transformación (10 minutos)

Con `withColumn()` para la columna calculada y `groupBy().agg()` para la agregación, reproduce exactamente el mismo cálculo que ya hacías con pandas.

Sumé `n_emergencias` como entero por provincia para comparar la carga acumulada con el mismo cálculo de dbt. [Job de Spark](../../psets/proyecto/procesamiento/job_spark.py).

### Paso 3: corre el job y compara contra pandas (5 minutos)

Confirma que el resultado de Spark coincide con el resultado que ya conocías de pandas.

Spark, dbt y la suma independiente del CSV devolvieron los mismos totales provinciales. Pichincha registró 404.417 y Guayas 389.690. El total fue 1.642.741.

## Antes de la próxima sesión

Ya reescribiste una transformación de tu proyecto para que corra en particiones, sobre un histórico ya acumulado.

Pregunta: hoy procesaste un histórico ya acumulado, de una sola vez. ¿Qué pasa si tu proyecto necesita reaccionar a cada dato nuevo apenas llega, sin esperar a que se acumule un lote?

Si la decisión pierde valor entre lotes, publicaría eventos en un log, con claves y fechas, y usaría un consumidor que procese y monitoree cada llegada.
