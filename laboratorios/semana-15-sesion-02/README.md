# Juan Cadena, 329220

## Semana 15, Sesión 2: Laboratorio Integrador II

> Objetivo: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso.

**Sin lectura nueva.**

## El caso

Dos hoteles en Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de las llegadas de esa semana vuelve a vender, apostando a que esas reservas se van a cancelar. Las dos formas de equivocarse no cuestan lo mismo:

| Error | Qué pasa | Costo |
|---|---|---|
| Se sobrevende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se sobrevende y la reserva se cancela | La habitación queda vacía | 100 euros |

Tu trabajo: un modelo que estime la probabilidad de cancelación de cada reserva, puesto a correr cada lunes, vigilado mes a mes y explicado al stakeholder del negocio.

## Los datos

[`starter/reservas_hotel.parquet`](./starter/reservas_hotel.parquet): 119 208 reservas con llegada entre el 1 de julio de 2015 y el 31 de agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle). Las publicaron Nuno Antonio, Ana de Almeida y Luís Nunes en [*Data in Brief*, 22 (2019), 41-49](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. La descripción de cada columna está en la página de Kaggle; el objetivo es `is_canceled`.

El archivo ya está limpio: la fecha de llegada viene armada en `arrival_date`, el texto `"NULL"` de `country`, `agent` y `company` es un nulo, y se quitaron 180 reservas sin huéspedes y 2 con una tarifa imposible. Las filas idénticas se conservan: el dataset no trae identificador (`id_reserva` es el número de fila del original), y los autores dicen que cada fila es una reserva.

## Cómo se trabaja

Todo corre desde la carpeta `starter/`, con MLflow en el puerto 5050:

```
cd laboratorios/semana-15-sesion-02/starter
```

Son seis etapas. En cada una completas los `TODO` del archivo que dice la tabla, corres el script y después `python comprobar.py`. Pasas a la siguiente etapa cuando la tuya dice `OK`: cada script lee lo que dejó el anterior. Los scripts corren sin resolver; la salida de la primera corrida es parte del laboratorio.

| Etapa | Integra | Archivos | `TODO` |
|---|---|---|---|
| 1. El warehouse | Semanas 5 y 11 | `cargar.py` | 1 y 2 |
| 2. Entrenar y elegir | Semanas 9 a 11 | `entrenar.py`, `hotel.py` | 3 a 5 |
| 3. Registrar | Semanas 11 y 13 | `registrar.py` | 6 y 7 |
| 4. Puntuar la semana | Semana 12 | `puntuar_semana.py`, `test_puntuar_semana.py` | 8 a 10 |
| 5. Monitorear y decidir | Semanas 13 a 15 | `monitorear.py` | 11, y dos pasos sin `TODO` |
| 6. Comunicar | Semana 14 | este README | |

`hotel.py` es lo que comparten todas las etapas: las columnas del modelo, la preparación, los costos y `leer(periodo)`, que trae un período desde DuckDB.

## Etapa 1: el warehouse

`cargar.py` crea `hotel.duckdb` con la tabla `reservas` y la vista `reservas_modelo`, que agrega el período de cada reserva: entrenamiento hasta 2016, validación de enero a abril de 2017 y producción de mayo a agosto de 2017. El período de producción hace de "el futuro": el modelo no lo ve hasta la Etapa 5.

```
python cargar.py
```

- [x] Corrí `cargar.py` sin resolver y leí el período provisional.
- [x] TODO 1: el período sale de `arrival_date`.
- [x] TODO 2: el resumen por período muestra reservas, tasa de cancelación y fechas.
- [x] `comprobar.py` dice `Etapa 1: OK`.

**Respuesta 1 (TODO 1 y 2):** con el período provisional, ¿desde qué fecha empezaba la validación? Si el modelo se usa por primera vez en enero de 2017, ¿qué sabría al entrenar que ese día todavía no existe?

La validación provisional comenzaba el **1 de julio de 2015** y llegaba hasta el **30 de abril de 2017**, igual que el rango provisional de entrenamiento. El reparto por ID dejaba **14.760 reservas con llegada de enero a abril de 2017** en entrenamiento. Al empezar enero aún no se habría podido observar si esas reservas se cancelaron o si sus huéspedes llegaron. Con el corte por fecha de llegada quedan 78.589 reservas para entrenamiento (hasta diciembre de 2016), 18.442 para validación (enero–abril de 2017) y 22.177 para producción simulada (mayo–agosto de 2017). [Salida provisional](evidencia/01_carga_provisional.txt).

## Etapa 2: entrenar y elegir

`entrenar.py` entrena una regresión logística (la línea base) y un bosque aleatorio, elige el umbral de cada uno por costo en validación y deja las dos corridas en el experimento `cancelaciones-hotel` de MLflow.

```
python entrenar.py
```

- [x] TODO 3: `mejor_umbral` devuelve el umbral de menor costo.
- [x] TODO 4: cada corrida guarda sus métricas y el pipeline como artefacto `modelo`.
- [x] Corrí `entrenar.py` y leí el costo de los dos modelos.
- [x] TODO 5 (`hotel.py`): quité la columna que no se conoce al puntuar, y volví a correr `entrenar.py`.
- [x] `comprobar.py` dice `Etapa 2: OK`.

**Respuesta 2 (antes del TODO 5):** costo 0 y recall 1.0 en los dos modelos. ¿Qué columna lo explica? ¿Qué día se conoce su valor?

La causante era `reservation_status`. Su valor final se conoce el día en que se cancela, cuando se confirma la ausencia tras la llegada prevista o al hacer el check-out, según el caso. El lunes no puedo saber ese resultado para todas las llegadas de la semana. Con esa columna ambos modelos dieron **€0 de costo y recall 1,0000**. Esa corrida sirve para mostrar la fuga. [Corrida con fuga](evidencia/02_entrenamiento_con_fuga.txt).

**Respuesta 3 (después del TODO 5):** ¿qué modelo gana, con qué umbral y qué costo? ¿Cuánto ahorra, en euros y en porcentaje, frente a no sobrevender nunca?

Gana el **bosque aleatorio** con umbral **0,50** y costo de **€421.900** sobre las 18.442 reservas de validación. La regla de no sobrevender cuesta **€673.600**. El ahorro simulado es **€251.700 (37,37 %)**. En caso de empate de costo entre umbrales uso el más alto, que marca la misma cantidad de reservas o menos.

| Modelo | Umbral | Costo | Recall | Precisión | PR-AUC | Brier |
|---|---:|---:|---:|---:|---:|---:|
| Regresión logística | 0,55 | €444.100 | 0,4963 | 0,8645 | 0,8347 | 0,1377 |
| Bosque aleatorio | 0,50 | €421.900 | 0,5806 | 0,8487 | 0,8585 | 0,1256 |

La regresión tuvo mayor precisión, pero el bosque recuperó más cancelaciones y resultó **€22.200** más barato con los costos del enunciado. Elegí por costo en validación. Los meses de mayo a agosto quedaron para evaluar la decisión ya fijada. [Corridas y registro](evidencia/04_ejecucion_final.txt).

## Etapa 3: registrar

`registrar.py` toma la corrida más barata de la última ejecución de `entrenar.py`, la registra como una versión nueva de `cancelaciones-hotel` con su umbral como etiqueta y le pone el alias `produccion`.

```
python registrar.py
```

- [x] TODO 6: las corridas quedan ordenadas por `metrics.costo_validacion`.
- [x] TODO 7: la versión nueva tiene el alias `produccion`.
- [x] Vi la versión, su etiqueta `umbral` y su corrida en la pestaña **Models** de MLflow.
- [x] `comprobar.py` dice `Etapa 3: OK`.

**Respuesta 4:** en MLflow, el experimento tiene también las corridas con costo 0. ¿Por qué `registrar.py` no eligió una de ellas? Si alguien pregunta dentro de un mes con qué columnas se entrenó el modelo de `produccion`, ¿dónde lo ves?

Las corridas de costo cero pertenecen a una ejecución anterior. El registro filtra por `params.ejecucion` para tomar los dos modelos de la última ejecución y dentro de ese grupo los ordena por `metrics.costo_validacion`. En **Models → cancelaciones-hotel → versión con alias `produccion` → Source Run**, puedo abrir los parámetros de la corrida y leer `columnas`. La etiqueta `umbral` queda en la versión y el pipeline con su firma queda en el artefacto `modelo`. [Captura del registro](evidencia/09_registro_mlflow.png).

## Etapa 4: puntuar la semana

`puntuar_semana.py` carga la versión `produccion` y su umbral desde el registro, trae de DuckDB las llegadas de la semana y escribe `semana_<lunes>.csv`, con la versión que puntuó cada reserva.

```
python puntuar_semana.py 2017-08-07
pytest -v
```

- [x] TODO 8: la consulta trae las llegadas del lunes al domingo.
- [x] TODO 9: `puntuar` devuelve las cinco columnas del docstring.
- [x] TODO 10: `test_sobrevender_sigue_al_umbral` tiene sus `assert`, y `pytest -v` pasa.
- [x] `comprobar.py` dice `Etapa 4: OK`.

**Respuesta 5:** ¿cuántas llegadas tiene la semana del 7 de agosto y cuántas se sobrevenden? Esta decisión se toma en lote, el lunes. ¿Qué tendría que pasar en el hotel para que hiciera falta puntuar cada reserva en línea, al momento de hacerla?

Del 7 al 13 de agosto hay **1.089 reservas con llegada programada**. El bosque, versión 1, marcó **236 (21,67 %)** para sobrevender en la simulación. Puntuaría en línea si el hotel necesitara decidir en el momento de confirmar cada reserva, por ejemplo, si la disponibilidad cambia durante el día y el sistema de ventas debe aceptar o frenar la sobreventa en segundos. El flujo de este laboratorio simula la decisión semanal. [Salida por reserva](starter/semana_2017-08-07.csv).

**Respuesta 6 (TODO 10):** antes de escribir los `assert`, ¿qué decía `pytest` de `test_sobrevender_sigue_al_umbral`? ¿Por qué eso no prueba nada?

Decía **`PASSED`**. La prueba construía las salidas con umbral 0,30 y 0,40 pero terminaba sin comprobarlas. Una decisión equivocada también habría pasado si el código no lanzaba una excepción. Ahora exige que con 0,30 se marquen las tres reservas y con 0,40 ninguna. Una prueba adicional verifica que el redondeo del CSV no cambie la decisión. [Salida antes de los `assert`](evidencia/03_pytest_sin_assert.txt).

## Etapa 5: monitorear y decidir

`monitorear.py` puntúa las reservas de mayo a agosto de 2017 con la versión `produccion` y arma, mes por mes, el recall, el costo con y sin modelo, el PSI de `lead_time` contra el entrenamiento y una decisión. Después, la tasa de reubicación de los huéspedes de Portugal y del resto. El criterio está en las constantes del principio del archivo.

```
python monitorear.py
```

- [x] TODO 11: `psi`, la misma función de la Semana 14, Sesión 1.
- [x] `con_decision`, sin `TODO`: sigue el docstring.
- [x] `reubicados_por_grupo`, sin `TODO`: sigue el docstring.
- [x] `comprobar.py` dice `Etapa 5: OK`.

**Respuesta 7:** ¿qué meses dicen `ajustar`, y por cuál de las dos condiciones cada uno? ¿Algún mes dice `retirar`? ¿Qué significa eso en euros?

El recall de referencia fue **0,5806** y su 85 % es **0,4935**. El límite del PSI es **0,25**. **Julio** pide ajustar por ambos criterios (recall **0,473**, PSI **0,308**). **Agosto** pide ajustar por recall (**0,436**) y su PSI quedó debajo del límite (**0,227**). Mayo y junio dicen `mantener`.

Ningún mes dice `retirar` porque el costo con el modelo quedó por debajo del costo de no sobrevender. En julio la diferencia fue **€30.800** (€198.400 frente a €167.600) y en agosto **€34.200** (€181.400 frente a €147.200). Si el costo con el modelo alcanza o supera el de la regla en un mes, la condición de retiro tiene prioridad. [Resultados mensuales](starter/monitoreo.csv).

**Respuesta 8:** el PSI compara cada mes contra todo el entrenamiento, que incluye eneros y febreros. ¿El PSI de julio mide deriva, o mide el verano? ¿Contra qué referencia compararías julio de 2017?

El PSI de **0,308** muestra que cambió la distribución de `lead_time` frente al histórico completo. Al comparar con julio de **2015 y 2016**, conservando los mismos cortes, el PSI baja a **0,076**. Esto es compatible con un efecto del verano. Para decidir si el cambio requiere intervención también separaría por hotel y revisaría el recall y el costo. En julio el recall sigue por debajo del piso aunque se use la referencia estacional. [Contraste estacional](evidencia/06_revision_cruzada.txt).

**Respuesta 9:** ¿qué meses salen para revisar? De cada 100 huéspedes de Portugal que llegaron en julio, ¿a cuántos se reubicó? ¿Y del resto? `country` es una columna del modelo: ¿la dejarías? ¿Qué necesitas saber para decidirlo, y quién decide?

Salen para revisar **julio y agosto**. En julio el modelo habría reubicado **12,6 de cada 100 reservas que llegaron de Portugal** (73 de 578), frente a **8,8 de cada 100 del resto** (242 de 2.748). En agosto fueron **9,6** frente a **6,5**. La unidad de estos cálculos es la reserva que llegó. Los países desconocidos se agrupan en «resto». En este período todas las reservas tenían país informado.

Dejaría `country` en este experimento para documentar la comparación y pediría evidencia adicional antes de autorizar su uso operativo. Mediría un candidato sin esa columna con el mismo corte temporal y compararía costo, recall y carga de reubicación por hotel, canal y origen, con denominadores suficientes. La diferencia observada justifica una revisión. La gerencia y operaciones tienen que decidir con cumplimiento o privacidad qué uso es aceptable y qué impacto pueden asumir. [Tasas y denominadores](starter/reubicados.csv).

## Etapa 6: comunicar

Con los números de `monitoreo.csv` y `reubicados.csv`, escribe lo que le dirías el 1 de septiembre de 2017 a la gerencia del hotel, que decide si el modelo sigue.

**El título (la conclusión, en una oración):**

Recomiendo mantener la política de no sobrevender con el modelo y evaluar otro enfoque en paralelo, sin que sus predicciones cambien el inventario.

**El número que la sostiene, en euros, con su supuesto:**

De mayo a agosto el costo simulado bajó de **€899.800 a €625.700**, un ahorro estimado de **€274.100 (30,46 %)**. El cálculo supone **€200** por reserva sobrevendida cuyo huésped llega y **€100** por reserva cancelada cuya habitación se deja vacía, sin incorporar otros costos ni restricciones de capacidad. [Verificación de costos](evidencia/06_revision_cruzada.txt).

**La limitación que tienen que conocer:**

El ahorro simulado original depende de qué reservas se consideran elegibles. De las **236** marcas de la semana de ejemplo, **179** correspondían a cancelaciones documentadas antes del lunes. Al excluir las cancelaciones ya conocidas, el costo del bosque sube **€198.900 por encima de la regla** en los cuatro meses (€249.100 frente a €50.200). Además, en julio y agosto cayó el recall y apareció una diferencia en la tasa simulada de reubicación. [Sensibilidad al corte del lunes](evidencia/07_sensibilidad_al_lunes.txt).

**El pedido (qué decisión necesitas de ellos):**

El 1 de septiembre pediría a gerencia autorizar una prueba en paralelo sin sobreventa adicional y guardar la foto de cada lunes con reservas vigentes, características e inventario por hotel. Operaciones y cumplimiento revisarían costo y reubicaciones, y gerencia decidiría si el ahorro comprobado y la capacidad del hotel permiten pasar a un piloto.

## Checklist final

- [x] `python comprobar.py` dice `OK` en las cinco etapas.
- [x] `pytest -v` pasa.
- [x] Las nueve respuestas y la Etapa 6 están escritas, con sus números.
- [x] Hiciste commit y push de `starter/` y de este README a tu fork (`hotel.duckdb` y el registro de MLflow no se suben).

**Si terminas antes:** agrega `assigned_room_type` a `CATEGORICAS`, vuelve a correr `entrenar.py` y compara el costo. ¿Cuándo se conoce el tipo de habitación asignada? ¿La usarías para puntuar la semana?

En el diagnóstico separado, el bosque con `assigned_room_type` dio **€419.200** (umbral **0,45**), frente a **€421.900** sin esa variable. La regresión bajó de €444.100 a €441.200. El campo refleja la habitación finalmente asignada, que puede cambiar por solicitud del huésped o por decisiones operativas, incluida la sobreventa. Solo la consideraría con un registro histórico de la asignación disponible cada lunes. La versión registrada usa el tipo **reservado**. [Corrida opcional](evidencia/05_diagnostico_habitacion.txt) · [Descripción de variables del estudio original](https://pmc.ncbi.nlm.nih.gov/articles/PMC6297060/).

## Guía para reproducir la entrega

### Preparar MLflow y Python

En el Dev Container del curso, MLflow se inicia en el puerto 5050. Si hace falta levantarlo, desde la raíz del repositorio ejecuta `bash .devcontainer/mlflow-server.sh` y luego entra a `laboratorios/semana-15-sesion-02/starter`. El contenedor trae las dependencias del curso.

En Windows, desde la raíz del repositorio, estos comandos preparan un entorno dedicado y levantan el servidor en una primera terminal de PowerShell. Si ya tienes un MLflow del curso corriendo en 5050, usa ese servidor.

```powershell
cd laboratorios/semana-15-sesion-02
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r starter\requirements.txt
cd starter
New-Item -ItemType Directory -Force .mlflow | Out-Null
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
..\.venv\Scripts\python.exe -m mlflow server --host 127.0.0.1 --port 5050 --waitress-opts='--threads=2' --backend-store-uri sqlite:///.mlflow/hotel.db --artifacts-destination .mlflow/artefactos
```

### Ejecutar de principio a fin

Abre otra terminal en `starter/`. En PowerShell activa el entorno con `..\.venv\Scripts\Activate.ps1` o usa `..\.venv\Scripts\python.exe` en lugar de `python`. Con el servidor listo en [localhost:5050](http://127.0.0.1:5050), corre lo siguiente en orden.

```powershell
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5050'
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
python cargar.py
python entrenar.py
python registrar.py
python puntuar_semana.py 2017-08-07
python monitorear.py
python comprobar.py
python -m pytest -v
```

En Bash, define las mismas variables con `export`. `comprobar.py` muestra el estado de cada etapa. Si vuelves a entrenar, vuelve a registrar antes de puntuar o monitorear. El alias puede apuntar a otra versión después de un rerun; cada cálculo carga una sola versión y usa el umbral de esa versión.

La prueba opcional se ejecuta con `python entrenar.py --diagnostico-habitacion`. Sus corridas van a un experimento separado. La evidencia del antes de corregir los ejercicios se conserva en `evidencia/`.

## Revisión adicional del corte semanal

Para aproximar el inicio del lunes, estimé la fecha de alta como `arrival_date - lead_time` y seleccioné reservas ingresadas antes del lunes que todavía no habían sido canceladas. Excluí las altas del propio lunes porque la fuente no incluye hora. Los autores indican que varias variables provienen del estado del día anterior a la llegada, que puede ser después del lunes. La variante de diagnóstico usa solo `lead_time`, mes de llegada y hotel. Las fechas de cancelación sirven para reconstruir la elegibilidad y quedan fuera de las entradas. Esta aproximación todavía necesitaría contrastarse con una captura real del sistema. [Método de extracción y diccionario de variables](https://pmc.ncbi.nlm.nih.gov/articles/PMC6297060/).

```powershell
python entrenar.py --solo-activas
python sensibilidad_al_lunes.py
```

El experimento separado conserva los mismos cortes por fecha de llegada. El candidato se elige por costo en validación. El script compara el comportamiento sobre mayo–agosto y deja intacto el alias de la actividad.

| Prueba de mayo a agosto | Con modelo | Sin modelo | Ahorro del modelo |
|---|---:|---:|---:|
| Replay exigido por el enunciado | €625.700 | €899.800 | €274.100 |
| Mismo bosque, excluyendo cancelaciones anteriores al lunes | €249.100 | €50.200 | −€198.900 |
| Mismo bosque, solo reservas ingresadas antes del lunes y aún vigentes | €235.100 | €36.000 | −€199.100 |
| Candidato ajustado sobre reservas vigentes | €36.000 | €36.000 | €0 |

En validación, los dos modelos de reservas vigentes eligieron el umbral **0,95** y empataron con la regla en **€40.000**. Ese umbral no marcó ninguna reserva. En el diagnóstico conservé el bosque como referencia por su mayor PR-AUC, **0,0676** frente a **0,0415** de la regresión. Su desempeño confirma que, con la información usada y los costos propuestos, el candidato termina tomando la misma decisión que la regla. [Entrenamiento de la cohorte del lunes](evidencia/08_entrenamiento_vigentes.txt) · [Comparación de escenarios](evidencia/07_sensibilidad_al_lunes.txt).

### Archivos para revisar

| Archivo | Contenido |
|---|---|
| [`starter/`](starter/) | Parquet de origen, dependencias, scripts, comprobador del profesor y pruebas. |
| [`semana_2017-08-07.csv`](starter/semana_2017-08-07.csv) | Una fila por reserva, con probabilidad, decisión y versión usada. |
| [`monitoreo.csv`](starter/monitoreo.csv) | Costo y decisión por mes, recall y PSI de `lead_time`. |
| [`reubicados.csv`](starter/reubicados.csv) | Tasas entre reservas que llegaron, denominadores y marca de revisión. |
| [`evidencia/`](evidencia/) | Observaciones iniciales, corridas y verificación de la entrega. |

`starter/hotel.duckdb` y `starter/.mlflow/` se regeneran localmente y están excluidos de Git.

## Revisión final

**Mi autoevaluación es 9,5/10.** El comprobador del profesor da `OK` en las cinco etapas y las ocho pruebas pasan. Las respuestas están respaldadas por las corridas y los CSV. Volví a calcular los costos desde las decisiones por reserva y comprobé el rango de fechas, la identidad de la versión y los denominadores por grupo. [Ejecución de la entrega](evidencia/04_ejecucion_final.txt) · [Revisión cruzada](evidencia/06_revision_cruzada.txt).

La principal mejora para un uso real sería capturar cada lunes las reservas **vigentes**, sus datos y el inventario, y repetir una evaluación prospectiva por hotel. La prueba adicional reconstruye parte de la disponibilidad con fechas, pero faltan esas capturas y los costos reales de reubicación. Por eso el resultado respalda mantener la política actual mientras se recopila evidencia.

### Mejora posterior

Implementé el [modelo semanal calibrado y el registro para evaluar en paralelo](REVISION_LUNES.md). La regresión redujo el error de probabilidad en la prueba histórica y el umbral económico siguió indicando mantener la política actual. Forzar un cupo concentró las reubicaciones simuladas en el grupo de Portugal incluso con el origen fuera de las entradas. Las cinco etapas originales siguen en **OK** y pasaron las **14 pruebas** de la entrega y del nuevo flujo. [Verificación final](evidencia/10_revision_mejoras.txt)
