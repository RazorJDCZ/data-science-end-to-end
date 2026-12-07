# Modelo semanal y prueba en paralelo

Este anexo evalúa qué conviene hacer con las reservas vigentes al inicio del lunes. El alias de MLflow y los CSV de la entrega conservan el flujo de la práctica del profesor.

## Qué probé

Usé semanas completas. Entrené con 42.557 reservas, calibré con 4.347, elegí con 5.395 y evalué con 11.827 de 17 semanas. La prueba es un replay retrospectivo de meses que ya se revisaron en el laboratorio original.

Comparé dos tasas fijas con regresiones regularizadas. Evalué el plazo original frente a separarlo en edad de la reserva y días hasta la llegada. Ajustar el intercepto en enero y febrero permitió calibrar el nivel de riesgo conservando el orden de los puntajes. La validación de marzo y abril favoreció la regresión calibrada con plazo, calendario y hotel. El origen, estado final, habitación asignada y demás variables potencialmente posteriores al lunes quedaron fuera de las entradas. [Cortes y modelo](evidencia/lunes/modelo_sombra.json) · [Validación](evidencia/lunes/validacion_lunes.csv)

## Resultados en prueba

| Métrica | Tasa histórica fija | Tasa reciente fija | Regresión calibrada |
|---|---:|---:|---:|
| Brier, menor es mejor | 0,02935 | 0,02940 | **0,02887** |
| PR-AUC | 0,02976 | 0,02976 | **0,03789** |
| Probabilidad media de cancelación | 5,16 % | 5,27 % | **3,20 %** |
| Costo con el criterio económico | €35.200 | €35.200 | €35.200 |

La tasa observada fue **2,98 %**. La mejora en Brier frente a la tasa reciente quedó entre **0,00031 y 0,00076** al remuestrear semanas históricas completas. El intervalo describe ese replay. Falta validar la mejora con datos prospectivos.

Con los costos del caso, la sobreventa tiene ventaja esperada si la probabilidad de cancelar supera **66,7 %**: hay €100 de beneficio si se cancela y €200 de costo si llega. El puntaje máximo fue **8,64 %**. El criterio económico marcó cero reservas y la recomendación es **mantener la política de no sobrevender con el modelo**.

### Qué pasaría si se forzara un cupo

Marcar el 5 % superior por hotel y semana costaría **€143.100**. Repartir esas mismas 574 marcas sin puntaje costaría **€146.100** y no sobrevender costaría **€35.200**.

| Origen | Cancelación observada | Probabilidad media | Reubicación con cupo por puntaje | Reubicación con cupo sin puntaje |
|---|---:|---:|---:|---:|
| Portugal | 10,32 % | 3,23 % | 14,31 % (245 de 1.712) | 4,67 % |
| Resto | 1,56 % | 3,20 % | 3,13 % (306 de 9.763) | 4,93 % |

El modelo subestima el riesgo en Portugal y lo sobreestima en el resto. Excluir el origen de las entradas no evitó la concentración al forzar el cupo. El calendario, el plazo y la mezcla de hoteles podrían influir. La prueba no identifica la causa. El origen queda para auditoría y se señalan los grupos con pocos datos. [Detalle por origen y hotel](evidencia/lunes/subgrupos_lunes.csv)

## Reproducir el análisis y capturar un lunes

Desde `starter/`, con el entorno del README:

~~~powershell
python cargar.py
python modelo_lunes.py
python -m pytest -v
~~~

El modelo JSON guarda coeficientes y métricas agregadas. La captura queda en `starter/sombra_local/semanas.sqlite`, ignorado por Git. Usa IDs sin nombres ni contactos.

| CSV del hotel | Columnas exactas |
|---|---|
| Reservas vigentes | `id_reserva,hotel,fecha_alta,arrival_date,estado` |
| Inventario al corte | `hotel,fecha,habitaciones_libres,capacidad_reubicacion` |
| Resultados confirmados | `id_reserva,is_canceled,grupo` |

Usa fechas `AAAA-MM-DD`, hoteles `City Hotel` y `Resort Hotel`, estado `activa` y siete fechas de inventario por hotel. El resultado es `0` o `1` y el grupo es `Portugal`, `resto` o `desconocido`. La captura acepta altas anteriores al lunes. El inventario se registra para una evaluación posterior. `marca_sombra` describe una decisión hipotética y el flujo nunca cambia las ventas.

Configura las variables con las fechas reales. Incluye el desfase horario en `$capturado` y `$observado`. El flujo valida el lunes en Lisboa y admite la conciliación desde el lunes siguiente.

~~~powershell
python sombra.py capturar --reservas reservas.csv --inventario inventario.csv --capturado-en $capturado
python sombra.py conciliar --lunes $lunes --resultados resultados.csv --observado-en $observado
~~~

Reenviar el mismo lote conserva su huella. El flujo rechaza cambios en una captura registrada y exige un resultado por cada ID. Las pruebas del contrato usan casos sintéticos identificados como tales. Los resultados de este anexo proceden del Parquet del laboratorio. Todavía hacen falta capturas e inventario reales para valorar un piloto.
