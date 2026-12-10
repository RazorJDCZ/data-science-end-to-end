# Criterio de retirada del pronóstico ECU 911

El pronóstico estima conteos a tres días y se usa como apoyo para planificar.
La coordinación mantiene la última palabra sobre personal y equipos.
Aplico los mismos criterios al piloto y a futuras versiones. Son umbrales de
operación propuestos para el laboratorio. Operaciones debe revisarlos con
sus datos de capacidad antes de automatizar decisiones.

## Reemplazo

Cuando se pausa el modelo, el tablero marca la hora y el motivo y activa un
reporte revisado por la guardia: **el conteo del mismo día de la semana
anterior** (rezago de cuatro días desde la emisión para el objetivo t+3).
Sirve para mantener una referencia por cantón y día. Si el histórico tampoco
es confiable o el calendario cambió, la guardia registra el plan manual y
revisa las novedades con la coordinación zonal. La regla pierde parte de
la capacidad de seguir cambios recientes. Tuvo MAE 6,09 y costo 9,19,
frente a 5,23 y 8,02 del bosque en las mismas 6.272 observaciones. La
mediana de entrenamiento (ocho casos para todos los cantones) queda como
comparación y tuvo MAE 37,66. [Resultados reproducibles](../monitoreo/resultados_deriva.json).

## Cuándo actuar

Para decisiones semanales de desempeño cierro la semana de **fecha objetivo**
al tener verdad para al menos 90 % de los cantones-día previstos de la
versión evaluada (1.412 de 1.568). Si no hay cobertura, abro una revisión
de datos y reinicio el conteo de semanas consecutivas. El costo ponderado cuenta 2
puntos por cada caso faltante y 1 por cada caso de más.

| Respuesta | Señal medida y condición | Motivo y acción |
|---|---|---|
| Revisar entradas | PSI de conteo diario o media de 7 días >0,02 en una ventana completa de 1.568 pronósticos | Un cambio de cobertura o de mezcla puede cambiar la carga prevista. Datos revisa el lote, el calendario y el error por grupo antes de recomendar un ajuste. Una ventana basta para abrir la revisión. |
| Ajustar | MAE semanal >6,00 en dos semanas maduras consecutivas de la misma versión | El límite supera el MAE de 5,23 del replay de cuatro semanas. Dos semanas evitan atribuir a todo el modelo un día atípico. Datos prueba un candidato y lo compara con el actual y la regla. |
| Revisar carga alta | Faltantes medios ≥5 casos por cantón-día en ese grupo durante dos semanas maduras, con mínimo 200 pares y cobertura ≥90 % del grupo (353 de 392 en una semana completa) | El costo de quedarse corto cae en las coordinaciones con mucha demanda. Operaciones revisa dotación y zonas. Si la media alcanza 15 casos faltantes en una sola semana que cumpla la cobertura, esa cohorte pasa temporalmente a validación manual. |
| Retirar el modelo | Costo ponderado semanal ≥12,60 durante dos semanas maduras consecutivas | Es 1,5 veces el costo de 8,40 de la semana 11. Marca degradación operativa sostenida. Operaciones pasa al reporte de respaldo y activa la revisión de horarios y zonas afectadas. |
| Pausar el lote diario | Faltan predicciones válidas para el lote al cumplirse una hora desde el cierre de datos, una sola vez | Una estimación parcial o caducada puede sesgar la dotación. La guardia retira el lote del tablero y aplica el reemplazo mientras Datos recupera la carga. |

**Grupo de carga alta.** Se fija antes de la prueba usando el cuartil superior
de los promedios diarios de entrenamiento (56 cantones, corte 21,99
emergencias/día). En las cuatro semanas reales de prueba hubo **7,77 casos
faltantes medios** en ese grupo (1.568 observaciones) frente a **1,14** en el
resto (4.704). Son faltantes absolutos y se promedian también incluyendo las
filas sin faltantes. La diferencia no demuestra trato desigual por sí sola.
Un mismo faltante puede ser crítico en un cantón pequeño si cuenta con pocos
recursos. `python monitoreo/desempeno.py --por-carga monitoreo/referencia_deriva.json`
reproduce el cálculo por semana de fecha objetivo y versión deduplicando
reintentos. El conteo de pares esperados se coteja con el catálogo del lote.

## Responsables y retorno

Datos abre el incidente de entrada o propone el nuevo modelo. La coordinación
de Operaciones valida el efecto en la planificación y decide ajustar, pausar
o retirar. La guardia puede aplicar la pausa del lote al vencerse el plazo.
Operaciones informa a las coordinaciones zonales y al equipo del tablero el
alcance, la hora y el respaldo activo. Las zonas pueden reportar discrepancias
con fecha y cantón a la guardia, que documenta qué se decidió. Se guardan la
versión, la ventana y las métricas para poder revisar la decisión.

Antes de volver, el candidato debe superar el MAE y el costo de la regla y del
modelo previo en una prueba temporal sin etiquetas que se solapen con el
entrenamiento, con desglose por grupo y cobertura. Operaciones revisa también
que ningún grupo aumente sus faltantes y que pasen las pruebas del servicio.
Después se puntúa en paralelo durante dos semanas maduras completas, con
lotes vigentes y bajo los límites de ajuste y retiro. Datos registra la
referencia de deriva correspondiente y Operaciones autoriza volver a publicar.

## Qué mostró el monitoreo y qué falta por ver

- **13.2.** El registro de prueba abarcó un cantón y 21 predicciones. Por
  cobertura solo justifica investigar localmente el error. No alcanza para
  retirar el modelo a nivel nacional.
- **14.1.** El cambio de mezcla activó la revisión de PSI (0,3879 y 0,4148).
  El choque conceptual elevó a **67,85** los faltantes medios de carga alta
  en 392 pares de una semana simulada. Eso probaría la revisión manual del
  grupo. El retiro general requiere dos semanas con evidencia, y ambos
  choques se aplicaron por separado a la misma semana.
- **Punto ciego.** Un pico de pocas horas en un cantón de bajo volumen puede
  agotar recursos y diluirse en los conteos diarios y el promedio semanal,
  sin alterar el PSI agregado. Por eso se conserva el reporte zonal y el
  canal de incidentes de la guardia.
