# Monitoreo del modelo de emergencias

El servicio se usa para una prediccion diaria por canton. Las metricas de
sistema se conocen inmediatamente. El conteo real de emergencias se conoce al
cerrar la fecha objetivo, tres dias despues de preparar la entrada.

| Metrica | Tipo | Fuente | Cuando se conoce | Umbral de alerta |
|---|---|---|---|---|
| Disponibilidad | Sistema | Codigos HTTP de `/predecir_emergencias` | En cada peticion | Mas de 1 % de respuestas 500 o superiores en un dia |
| Errores de validacion | Sistema | Respuestas 422 | En cada peticion | Mas de 2 % en un dia |
| Latencia p50 y p95 | Sistema | Middleware de la API | En cada peticion | p95 mayor a 500 ms |
| Volumen de predicciones | Sistema | Registro JSONL | El mismo dia | Falta una prediccion para algun canton esperado |
| MAE por semana y version | Modelo | Registro JSONL unido con la muestra OBT | Al cerrar la fecha objetivo, hasta tres dias despues | MAE mayor a 6.0 durante dos semanas seguidas |
| Promedio de la prediccion | Modelo indirecta | Registro JSONL | El mismo dia | Cambio mayor a 30 % frente a las cuatro semanas anteriores |
| PSI de conteo diario y media de siete días | Deriva de datos | Entradas aceptadas por el servicio | Al completar 1.568 pares únicos cantón-día | Alguna de las dos variables supera 0,02 |
| Faltantes medios y costo ponderado por grupo | Modelo | Registro JSONL y conteo real | Cuando cierra la fecha objetivo | Ver [criterio de retirada](criterio_retirada.md) |

La media de las predicciones sirve como senal temprana, pero no demuestra que
el modelo se haya equivocado. El MAE necesita el conteo real y es la medida que
confirma el deterioro. El script `monitoreo/desempeno.py` calcula el MAE por
semana y por version para no mezclar el comportamiento de modelos distintos.

## Deriva

Probé el bosque de 60 árboles de la versión 2 con la muestra OBT de abril a
septiembre de 2026. La ventana es de **1.568 pronósticos** (224 cantones durante
siete días). Los cortes son los deciles distintos de cada variable en
entrenamiento, con extremos abiertos. La referencia, la ventana y el umbral
quedan en [el JSON de la versión 2](../monitoreo/referencia_deriva.json).
Usé semanas completas cuya fecha de emisión ya era posterior a la fecha de la
última etiqueta de entrenamiento (25 de agosto). Las fechas de la tabla son
de emisión. El costo ponderado da peso 2 a cada caso faltante y 1 a cada caso
de más, en puntos por cantón-día.

| Semana de emisión o escenario | PSI conteo | PSI media de 7 días | MAE | Costo ponderado | Alerta PSI |
|---|---:|---:|---:|---:|---|
| 31 ago., calibración | 0,0031 | 0,0076 | 4,88 | 7,74 | No |
| 7 sep., calibración | 0,0054 | 0,0068 | 5,26 | 8,34 | No |
| 14 sep., verificación | 0,0099 | 0,0129 | 5,34 | 8,32 | No |
| 21 sep., verificación | 0,0087 | 0,0115 | 5,41 | 7,70 | No |
| Cambio de mezcla, cantones de alta carga ×4 | 0,3879 | 0,4148 | 9,32 | 13,22 | Sí |
| Choque futuro, +50 % en alta carga | 0,0087 | 0,0115 | 18,73 | 36,47 | No |

El máximo de calibración fue **0,00761**. Le di 50 % de margen y redondeé
hacia arriba a la centésima (**0,02**). Después lo apliqué a las otras dos
semanas normales y a los escenarios, sin volver a escoger el umbral. Dos
semanas de verificación son una evidencia pequeña. Antes de operar con esta
regla, revisaría más semanas y calendarios locales.

Los escenarios usan la semana del 21 de septiembre. Para cambiar la mezcla,
muestreé pares reales de entrada y etiqueta con reemplazo, dando cuatro veces
más peso al cuartil alto de carga de entrenamiento. Es una prueba de estrés
de distribución, no una estimación del volumen extra que traerá un feriado.
Para el choque futuro mantuve las entradas y aumenté las etiquetas 50 % solo en
ese cuartil. Por eso el PSI queda exactamente igual al de la semana normal. El
error aumenta cuando llegan los conteos reales. También podrían cambiar la
mezcla de feriados, la cobertura geográfica o la dependencia entre variables
sin un gran cambio en estas dos distribuciones marginales.

Si solo alerta el PSI, reviso duplicados, cobertura y calendario, y espero
el resultado desagregado. Si también sube el error, reviso si hay un
problema de insumos o de desempeño. Si solo sube el error, reviso la verdad,
el calendario y cambios no observados antes de confirmar la causa.

### Ver la evidencia y repetir

Desde `psets/proyecto`, con las dependencias del curso:

```bash
python -m monitoreo.simular_deriva
python -m pytest -q
python monitoreo/desempeno.py
python monitoreo/desempeno.py --por-carga monitoreo/referencia_deriva.json
```

El script entrena localmente la misma configuración y escribe el
[resultado completo](../monitoreo/resultados_deriva.json) y la referencia,
sin consultar ni modificar el registro MLflow. El MAE histórico 80/20 de la
versión 2 se conserva para reproducibilidad. Para la comparación de
cuatro semanas de 14.2 usé el subconjunto posterior a todas las etiquetas
de entrenamiento. Allí el bosque obtuvo MAE 5,23 frente a 6,09 para copiar
el conteo del mismo día de la semana anterior.

La ruta `GET /deriva` muestra el número de pares únicos de la ventana, los
dos PSI y la alerta de la versión cargada. Antes de llenar la ventana muestra
`ventana_incompleta`. Si falta la referencia o corresponde a otra versión,
devuelve `referencia_no_disponible` y la alerta queda indeterminada. La ventana
es local a un proceso y se reinicia al reiniciar el servicio. Para este
laboratorio ejecuto un solo worker. Si se cambia de versión, hay que preparar
su referencia, reevaluar el umbral y usar `RUTA_REFERENCIA_DERIVA` si se
guarda fuera de la ruta por defecto.

El registro de prueba de la semana 13 tenía 21 predicciones de un solo cantón,
con MAE semanal entre 22,54 y 150,13. Eso sirve para validar el reporte y
evidencia por qué importa la cobertura. La tabla de 14.1 usa el replay
completo del OBT y permite evaluar el comportamiento sobre todos los cantones.
