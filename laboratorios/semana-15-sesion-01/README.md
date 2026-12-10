# Juan Diego Cadena, 329220

## Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

El artículo divide el ciclo en desarrollo y entrenamiento, evaluación y pruebas, despliegue y monitoreo, mantenimiento y mejora continua, y retirada. Cuando el modelo queda obsoleto o incumple una exigencia, pide documentar la salida, definir cómo conservar o eliminar los datos y dejar evidencia para auditoría.

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

Para decidir ese lunes necesito un criterio observable: cuánto error hace daño, cuántos períodos deben confirmarlo y quién puede cambiar el proceso. También necesito saber qué usaría el equipo si se apaga, porque dejarlo sin información tiene un costo.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

Pausaría el pronóstico automático al confirmar dos semanas completas con costo de error ≥12,60, o ese mismo día si un fallo deja el lote fuera de su plazo de uso. Operaciones toma la decisión con datos y avisa a las coordinaciones zonales. La guardia puede recurrir al conteo de la semana anterior o hacer el ajuste manual si faltan datos.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

Seguiría el criterio de dos semanas para el retiro general. La semana del 16 ya justifica ajustar y mostrar un rango con la tarifa vigente, porque el 46,8% pagó más de 20% por encima de su estimación. Conté en centavos para que un cobro exactamente 20% superior quede fuera. Apagar de inmediato evita más estimaciones engañosas, pero quita una referencia útil si fue un salto aislado. Esperar sin cambiar cómo se presenta el precio expone a los pasajeros otro período.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

Esperaría más error donde el modelo tuvo menos ejemplos de trayectos parecidos, aunque eso no dice por sí solo qué zona saldrá peor. Con el corte de 30 viajes, quedó **Harlem: 4 de 39 (10,3%)** frente a **4,4%** global. El tamaño de la muestra justifica revisar los cuatro casos con Operaciones antes de atribuirles una causa.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

El 23 se cumple la segunda semana por encima de 25% y `retirar` tiene prioridad sobre `ajustar`. La app deja de mostrar el importe de la versión vieja y pasa al rango del tarifario vigente si lo puede calcular. Si falta esa información, muestra que el estimado está temporalmente fuera de servicio antes de pedir el viaje. Operaciones comunica el cambio y datos conserva la versión y los cobros para el análisis.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

El repositorio no incluye el enunciado ni las opciones del ConcepTest. Mi conclusión previa fue acordar los límites y el reemplazo antes de que ocurra un incidente.

**Tu razonamiento:**

El global puede verse bien mientras un grupo ya asume más daño. Vigilaría a la vez el resultado por grupo y la madurez del dato, porque el tamaño de muestra y el retraso pueden cambiar la decisión.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

La comparación de votos requiere la discusión en pareja de la sesión.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

El 14 de diciembre el script dice **esperar** para la semana del 23. El recall **0,394** es provisional: su domingo fue el 29 de noviembre y los 21 días terminan el 20 de diciembre. Los contracargos que todavía no llegan cambian cuántos fraudes existieron y cuántos se dejaron pasar. Los cinco pasos del comprobador dieron `OK`.

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Las **tarjetas extranjeras**. Se enviaron a revisión 24 de 244 compras legítimas (unas **9,8 de cada 100**), frente a **3,5 de cada 100** en todo el conjunto anterior al cambio.

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

Ajustaría el proceso y haría una revisión humana de ese grupo. No aplicaría de entrada un límite distinto por origen. Fraude y Operaciones deberían decidir con Cumplimiento después de revisar volumen, costo, demoras y rechazos para los clientes, y comparar alternativas en pagos maduros. Si se confirma daño grave y el proceso de revisión no basta, el responsable puede pausar la decisión automática.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Con `python criterio_fraude.py --hoy 2026-12-21`, la semana del 23 pasa de **esperar** a **retirar**. Se confirman 82 fraudes en vez de 66 y su costo sube de US$1.717 parcial a **US$2.056**. La del 16 había costado US$2.359. Ya hay dos semanas maduras consecutivas sobre el umbral de US$1.734.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

En el registro local de 13.2 revisaría primero la cobertura: había 21 predicciones de un solo cantón. Sus errores ameritan revisar ese cantón, pero la muestra no permite activar el retiro de todo el sistema. En 14.1 el cambio de mezcla supera 0,02 y activa la revisión de entradas. El choque conceptual simula una sola semana y activa revisión inmediata del grupo de alta carga. El criterio general de dos semanas no se puede declarar cumplido con un solo período simulado. [Criterios y evidencia](../../psets/proyecto/docs/criterio_retirada.md).

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

En el cuartil de cantones con más emergencias históricas hubo más casos faltantes por cantón-día cuando el modelo subestimó. Eso puede dejar sin capacidad prevista a las coordinaciones que cubren más casos. También revisaría los cantones pequeños porque pocos casos pueden agotar sus recursos y el promedio no refleja la capacidad de cada zona.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II: el recorrido de las Semanas 8 a 15 (warehouse en DuckDB, entrenamiento, registro, predicción por lotes, monitoreo y criterio de retirada) en un solo proyecto, sobre reservas de hotel. Llega con MLflow respondiendo en tu Codespace (`bash .devcontainer/mlflow-server.sh` desde la raíz si no responde). El PSet 4 vence ese día.
