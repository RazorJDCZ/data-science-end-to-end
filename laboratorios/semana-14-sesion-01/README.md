# Juan Diego Cadena, 329220

## Semana 14, Sesión 1: Monitoreo en producción II: deriva de datos y deriva conceptual

> Objetivo de la sesión: distinguir deriva de datos de deriva conceptual en el modelo de tu proyecto, y diseñar una alerta que detecte cuál de las dos lo está degradando.

**Lectura previa de esta sesión:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 9: Continual Learning and Test in Production.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El Ejercicio 1 es un notebook (simula la deriva y elige el umbral); el Ejercicio 2, un script del servicio (la alerta queda ahí, corriendo con cada predicción).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la deriva de datos y qué es la deriva conceptual? Da un ejemplo de cada una.**

La deriva de datos cambia la distribución de las entradas, por ejemplo, si en un feriado llegan muchos más viajes al aeropuerto. La conceptual cambia la relación entre las entradas y el resultado. Por ejemplo, dos trayectos con la misma distancia y horario pasan a costar distinto si sube el precio del taxímetro.

**¿Por qué el artículo dice que hay que monitorear las dos, y no solo el desempeño del modelo?**

El desempeño puede tardar en conocerse, como cuando todavía no llega el cobro. Las entradas permiten detectar cambios de inmediato. También hay cambios de entrada que no perjudican el desempeño y cambios conceptuales que solo se ven al comparar la predicción con el resultado. Vigilar ambos me ayuda a decidir qué investigar.

## Pregunta de apertura

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Cambió lo que se cobra por el mismo trayecto. Una subida de tarifa por taxímetro encaja con lo observado. Mirar solo los viajes que llegan no lo mostraría: hace falta unir cada estimación con el cobro real y medir cómo cambia el error.

## Ejercicio 1: ¿deriva de datos o deriva conceptual?

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`ejercicio1_deriva.ipynb`](./starter/ejercicio1/ejercicio1_deriva.ipynb) entrena la versión 1 del modelo de la tarifa y simula semanas de 300 viajes: semanas normales, semanas de feriado con más viajes al aeropuerto (deriva de datos) y semanas con un aumento de la tarifa por taxímetro (deriva conceptual). Para cada una mide el PSI de dos features contra los viajes de entrenamiento y el MAE del modelo. Los 4 `TODO`: la fórmula del PSI, medir 200 semanas normales, y las dos derivas simuladas.

Corre todas las celdas antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1 y 2):** antes de medir las semanas normales, ¿qué PSI esperas para una semana en la que nada cambió? Después de medirlas: ¿cuál fue el máximo en 200 semanas?

Esperaba un PSI cercano a cero, aunque con 300 muestras iba a variar por azar. Después de 200 semanas, el máximo fue **0,1214** para distancia y **0,1091** para zona. Antes de completar los TODO, el notebook corrió de principio a fin, midió una sola semana normal y devolvió PSI cero incluso en el feriado.

**Respuesta 2 (TODO 3 y 4):** antes de correr, ¿qué esperas que pase con el PSI y con el MAE en la semana de feriado? ¿Y en la semana del aumento?

Antes de correr esperaba que en feriado subiera el PSI de distancia y zona por la mezcla de viajes. El MAE podía variar si los viajes que ganaban peso eran más fáciles o más difíciles. Con el aumento esperaba un MAE mayor y el mismo PSI que en la semana normal de esa misma semilla, ya que solo cambia la tarifa cobrada.

**Respuesta 3 (Paso 4):** en la semana de feriado con peso 8, el PSI es más de diez veces el de una semana normal. ¿Empeoró el modelo? ¿Por qué?

No empeoró en esta simulación. Al darle peso 8 a los viajes al aeropuerto, el PSI de distancia pasó de **0,0510** a **0,5422** y el MAE promedio bajó de **US$1,1919** a **US$0,9440**. El muestreo cambió el peso de tipos de viaje, conservó sus tarifas y dejó una mezcla que este modelo estimaba con menos error.

**Respuesta 4 (Paso 5):** ¿qué umbral de PSI elegirías para la alerta, y con qué dos números de la tabla lo justificas?

Elegiría **0,15**. La tabla reportó **0 de 200** falsas alertas normales y **195 de 200 (97,5%)** detecciones del feriado ×4. En 0,10 se detectaron todos los feriados, pero hubo ocho alertas normales. El 0,15 es un buen punto de partida para este servicio y este tamaño de ventana.

**Lo que mostró la simulación:**

| Escenario | PSI de distancia | PSI de zona | MAE |
|---|---|---|---|
| Semanas normales (máximo de 200) | 0,1214 | 0,1091 | US$1,3164 |
| Feriado, aeropuerto ×4 | 0,1887 | 0,1964 | US$0,9694 |
| Aumento de 20% | 0,0767 | 0,0615 | US$4,1638 |

El feriado y el aumento usan semilla 1. Cada máximo de la primera fila se tomó por separado entre las 200 semanas.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

El repositorio no trae la pregunta ni las alternativas del ConcepTest. Mi conclusión previa fue que un PSI alto merece revisión, y que la degradación se verifica con resultados reales.

**Tu razonamiento:**

El PSI mide la distribución de las entradas. En la simulación del feriado cambió la mezcla y el MAE bajó. Con el aumento ocurrió lo contrario: se mantuvieron las entradas y el error creció.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

La comparación de votos requiere la discusión en pareja de la sesión.

## Ejercicio 2: la alerta, en el servicio

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de la tarifa de la sesión pasada tiene ahora una ruta `/deriva`. [`deriva.py`](./starter/ejercicio2/deriva.py) trae `MonitorDeDeriva`: guarda los últimos 300 viajes que recibió el servicio y calcula el PSI de `distancia_km` y de `zona_origen` contra la referencia que guarda `entrenar.py` (`referencia_deriva.json`), con el umbral de 0.15. Los pasos 1 a 3 tienen `TODO` (las proporciones numéricas, las categóricas y el PSI); los pasos 4 (guardar solo los últimos viajes) y 5 (el estado, con la alerta) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`. Después:

```
python entrenar.py
python simular_semanas.py
```

[`simular_semanas.py`](./starter/ejercicio2/simular_semanas.py) manda al servicio una semana normal, una de feriado y una del aumento, y muestra `/deriva` después de cada una (no lo modifiques).

**Respuesta 1:** ¿qué dijo `/deriva` después de cada semana? ¿Alguna alerta te sorprendió, o te faltó?

Las cinco comprobaciones dieron `OK`. Con 300 viajes por ventana, la semana normal devolvió PSI **0,0534** (distancia) y **0,0546** (zona), sin alerta. En feriado fueron **0,2580** y **0,2211**, con alerta. Con el aumento fueron **0,0578** y **0,0477**, sin alerta. Esa última ausencia de alerta es coherente con que cambiaron los cobros.

**Respuesta 2:** la alerta del monitor no dijo nada en la semana del aumento, que es la que más empeora el modelo. ¿Qué alerta de la sesión pasada sí la habría visto, y por qué tarda más?

La alerta de MAE semanal del monitoreo de la sesión 13 detectaría el aumento del error. Tarda hasta que llegan los cobros y se pueden emparejar con las predicciones de esa versión.

**Respuesta 3:** escribe la regla que usaría el equipo para decidir, con las dos alertas (la de deriva de este ejercicio y la del MAE de la sesión pasada), si lo que pasa es deriva de datos, deriva conceptual o nada. ¿Qué haría en cada caso?

Con PSI y MAE normales mantengo el monitoreo. Con PSI alto y MAE estable reviso si la mezcla cambió por calendario o por una carga de datos defectuosa. Con MAE alto y PSI bajo verifico etiquetas, cambios de tarifa y variables que el monitor no cubre. Si suben ambos, investigo la calidad de entrada y el error por segmento antes de apostar por una sola causa.

**Si terminas antes:** el monitor mira solo dos features. Inventa una semana con deriva de datos que este monitor no vería. ¿Empeoraría el modelo?

Podrían concentrarse los viajes en la madrugada manteniendo zonas de origen y distancias. Este monitor no observa la hora. El efecto depende de si el modelo estima bien los trayectos nocturnos. Revisaría el MAE por franja antes de concluir.

## Ejercicio 3: la deriva de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio instrumentado de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: la simulación, en `monitoreo/`

Un notebook o un script que, con tus datos de prueba:

- mida el PSI de al menos dos de tus features en ventanas normales (del tamaño de lo que recibe tu servicio en un período), para saber cuánto se mueve sin que nada cambie;
- simule una deriva de datos y una deriva conceptual que tengan sentido en tu problema, y mida el PSI y tu métrica de la Semana 11 en cada una;
- elija el umbral de la alerta con esos números, y guarde la referencia que necesita el servicio.

### Entregable 2: la alerta, en el servicio

Un monitor de deriva en tu servicio (puedes adaptar `deriva.py`) con una ruta que diga el PSI de la ventana actual y si hay alerta, y una prueba en `servicio/test_api.py` que compruebe que la alerta se enciende con una ventana alejada de la referencia.

### Entregable 3: `docs/monitoreo.md`

Agrega la sección **Deriva**: la tabla de la simulación, el umbral elegido y por qué, y qué deriva no detecta tu alerta.

**En tu proyecto, ¿qué deriva de datos es la más probable, y empeoraría tu modelo? ¿Y qué deriva conceptual?**

Un feriado o un cambio de cobertura puede alterar el peso de los cantones de mayor volumen. Si solo cambia la mezcla, el error total puede subir porque estos cantones ya son más difíciles. Un evento que incremente la demanda futura de esos cantones sin un cambio visible en los conteos de entrada es un ejemplo de deriva conceptual. Probé los dos escenarios con la misma muestra local y el bosque de 60 árboles. [Resultados y comandos](../../psets/proyecto/docs/monitoreo.md#deriva).

**Si tu alerta de deriva se enciende y tu métrica de desempeño no cambia, ¿qué haces?**

Verifico el lote, la cobertura y el calendario y saco el error por grupo cuando se conocen las emergencias reales. Mantengo la versión si el cambio tiene una explicación, las métricas están dentro del criterio y Operaciones confirma que puede seguir usando la estimación.

## Antes de la próxima sesión

**Lectura:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

En las últimas cuatro sesiones construiste un servicio, un registro, métricas y alertas, con PSI, MAE, p95 y recall. ¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

**Equipo de datos.** La validación temporal del modelo por cantón dio un MAE de 5,67 y penalicé las subestimaciones al doble.

**Operaciones.** Probamos una estimación de la carga de emergencias con tres días de anticipación para apoyar la planificación por cantón.
