# Juan Diego Cadena, 329220

## Semana 14, Sesión 2: Comunicación técnica y ejecutiva de los resultados

> Objetivo de la sesión: adaptar la presentación de los resultados y limitaciones de tu proyecto a una audiencia técnica y a una audiencia ejecutiva.

**Lectura previa de esta sesión:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Hoy se escribe más de lo que se programa: los dos scripts preparan los números y los gráficos, y el trabajo es decidir qué se dice a quién.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hay que saber de la audiencia antes de preparar la presentación? ¿Qué recomienda hacer con la jerga técnica?**

Primero necesito saber qué decisión le toca tomar a la audiencia, qué le importa y qué tan familiarizada está con el tema. Para gerencia usaría el impacto y un gráfico con pocas cifras. Dejaría el detalle de cómo medí y validé el modelo para el equipo que pueda revisar esos supuestos.

**¿Qué lugar le da el artículo a las limitaciones y a la incertidumbre de los resultados?**

El artículo recomienda explicar los supuestos, qué tan confiable es el resultado y dónde podría cambiar. Eso debe aparecer en la presentación si afecta la decisión, junto con la evidencia que todavía falta.

## Pregunta de apertura

¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

Con una validación temporal, el bosque de emergencias por cantón obtuvo MAE de 5,67 y costo asimétrico de 8,40 por predicción.

En la prueba histórica, en cerca de ocho de cada diez pronósticos por cantón y día, la estimación quedó a cinco emergencias o menos del conteo real.

## Ejercicio 1: noviembre, para dos audiencias

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) tiene los 1156 viajes de noviembre del monitoreo de la Semana 13: la tarifa estimada por la versión 1, la cobrada y si el viaje tenía tarifa fija. [`graficos_tarifa.py`](./starter/ejercicio1/graficos_tarifa.py) calcula el resumen por semana y dibuja dos gráficos con los mismos datos, `grafico_tecnico.png` y `grafico_ejecutivo.png`. Los 3 `TODO`: el resumen, el gráfico técnico y el gráfico ejecutivo.

```
python graficos_tarifa.py
```

**Respuesta 1 (TODO 1):** el MAE pasó de 1.18 a 4.29. Antes de calcularlo: ¿qué número de la tabla le dirías a la gerente de operaciones, que nunca oyó hablar del MAE?

Diría cuántos viajes de cada cien terminaron pagando más de 20% por encima de la tarifa prevista. En la semana del 16 fueron **47 de cada 100** (144 de 308), frente a **3 de cada 100** al inicio de noviembre. Comparé en centavos para excluir los cobros exactamente 20% superiores.

**Respuesta 2 (TODO 2 y 3):** los dos gráficos usan los mismos viajes. Haz una lista de todo lo que cambia entre uno y otro: la métrica, el título, la cantidad de series, los colores.

El técnico usa MAE en dólares por viaje, dos series en distintos azules (taxímetro y fija) y la referencia punteada de US$1,17 en prueba. Su título enfoca de dónde salió el aumento del error. El ejecutivo usa una sola serie, el porcentaje que pagó más de 20% sobre lo estimado. Resalta en naranja las semanas afectadas, etiqueta cada barra y pone el hallazgo en el título.

**Respuesta 3:** escribe las dos diapositivas. Cada una tiene un título que es una oración completa, el gráfico y como máximo cuatro líneas.

**Diapositiva técnica** (para el equipo de datos):

**El error de la tarifa por taxímetro aumentó desde el 16 de noviembre.**

![MAE por semana y tipo de tarifa](starter/ejercicio1/grafico_tecnico.png)

- Comparé lo estimado con el cobro en los 1.156 viajes y agrupé por semana y tipo de tarifa.
- El MAE global pasó de US$1,18 la primera semana a US$4,29 la del 16. La serie de taxímetro concentra el salto.
- La referencia de US$1,17 es el MAE de prueba para todos los viajes juntos. Solo observamos cuatro semanas.

**Diapositiva ejecutiva** (para la gerente de operaciones):

**Casi la mitad de los viajes terminó con un cobro muy por encima de lo mostrado.**

![Porcentaje de viajes con cobro por encima de lo estimado](starter/ejercicio1/grafico_ejecutivo.png)

- El 16 de noviembre, 47 de cada 100 viajes superaron en más de 20% el precio mostrado y la diferencia promedio fue US$4,23 por viaje.
- Recomiendo mostrar el rango con la tarifa vigente mientras se corrige y se vuelve a probar el cálculo.
- Pido a Operaciones aprobar ese cambio hoy y facilitarnos el tarifario actualizado.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

El repositorio no incluye el enunciado ni las opciones del ConcepTest. Mi conclusión previa fue que el informe a gerencia debe cerrar con una decisión concreta.

**Tu razonamiento:**

El porcentaje de viajes con un cobro superior al mostrado explica a cuánta gente afecta. El MAE desagregado permite a datos localizar el problema. Las dos versiones necesitan indicar de dónde salen las cifras y qué haría el equipo.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

La comparación de votos requiere la discusión en pareja de la sesión.

## Ejercicio 2: el fraude, en dólares

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El reporte técnico de la Semana 13 decía que el recall de la semana del 16 cayó de 0.74 a 0.28. [`costos_fraude.py`](./starter/ejercicio2/costos_fraude.py) lo traduce a dólares con los costos de la Semana 11 (40 por fraude no detectado, 3 por revisar un pago legítimo). Los pasos 1 a 3 tienen `TODO`: los errores por semana, su costo y el costo de una semana normal. Los pasos 4 (la oración para la gerencia) y 5 (lo que cuesta un mes así) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python costos_fraude.py`.

**Respuesta 1:** ¿qué oración te dio el paso 4? ¿Qué le falta para que la gerente pueda decidir algo?

«La semana del 2026-11-16, el fraude que no detectamos y las revisiones costaron 2359 dolares, 2.7 veces una semana normal.» Le falta la acción recomendada, qué tiene que aprobar la gerente y el riesgo de actuar con datos que siguen llegando. El comprobador dio los cinco pasos en `OK`.

**Respuesta 2:** escribe el mensaje ejecutivo completo, en cinco oraciones como máximo: qué pasó, cuánto cuesta, qué recomiendan, qué necesitan y qué riesgo queda.

La semana del 16 de noviembre se nos pasaron 55 fraudes y revisamos 53 pagos legítimos. Estimamos un costo de US$2.359 frente a US$867 por semana normal, lo que serían US$5.968 adicionales en cuatro semanas si se repitiera lo observado. Recomiendo revisar de inmediato los pagos de mayor riesgo y probar el cambio de umbral con casos ya confirmados. Pido autorización para ese piloto y tiempo del equipo de revisión. La semana siguiente todavía está en confirmación y bajar el umbral puede demorar compras legítimas.

**Respuesta 3:** el costo de 40 dólares por fraude no detectado es una suposición de la Semana 11. ¿Dónde lo dirías, en el mensaje ejecutivo o en el técnico? ¿Qué pasa con tu recomendación si el costo real fuera la mitad?

En el informe técnico detallaría los US$40 por fraude no detectado y US$3 por revisión legítima. En el ejecutivo diría que el costo es una estimación y explicaría la sensibilidad si cambia la decisión. Con US$20 por fraude, la semana anormal cuesta **US$1.259** frente a **US$507** por semana normal, unas **2,5 veces** más o **US$3.008** adicionales en cuatro semanas. Mantendría el piloto y la revisión focalizada, con una justificación económica más conservadora.

## Ejercicio 3: los resultados de tu proyecto, dos veces

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable 1: `docs/resultados_tecnico.pdf`

Una diapositiva para otra persona del equipo de datos: el modelo y la línea base, la métrica de la Semana 11 con su esquema de validación, lo que mostró el monitoreo y las limitaciones, con los números.

### Entregable 2: `docs/resultados_ejecutivo.pdf`

La misma diapositiva para quien decide si se usa el modelo: un título que dice la conclusión, el resultado en la unidad de quien decide (dinero, tiempo, casos), qué recomiendan, qué necesitan y qué no hace el modelo. Sin el nombre del algoritmo ni de la métrica.

Puedes armar las dos diapositivas en lo que prefieras (Google Slides, PowerPoint, Markdown exportado) y guardarlas en PDF.

**¿Qué número de tu proyecto usaste en la versión ejecutiva que no aparece en la técnica? ¿De dónde salió?**

El **77,2%** de las estimaciones quedó a cinco emergencias o menos del valor real. Dividí los 4.845 pronósticos que cumplieron esa tolerancia entre los 6.272 de las cuatro semanas completas, por cantón y día. Cinco fue una tolerancia de comunicación, propuesta para discutir con Operaciones. [Cálculo reproducible](../../psets/proyecto/monitoreo/resultados_deriva.json).

**¿Qué limitación dejaste en las dos versiones, y cómo la dijiste en cada una?**

La técnica dice que el monitoreo de entradas no identificó el choque conceptual simulado, con PSI estable y un costo que subió de 7,70 a 36,47. La ejecutiva dice que una subida repentina de demanda puede pasar desapercibida hasta que se reportan los casos. Por eso la persona de guardia conserva la decisión. [Diapositiva técnica](../../psets/proyecto/docs/resultados_tecnico.pdf) · [Diapositiva ejecutiva](../../psets/proyecto/docs/resultados_ejecutivo.pdf).

Con ReportLab instalado, desde `psets/proyecto` se pueden volver a
exportar ambos PDF con `python docs/generar_diapositivas.py`.

## Antes de la próxima sesión

**Lectura:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

Hoy escribiste "qué no hace el modelo" en una diapositiva. Ahora imagina que sí lo hace mal: ¿bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse?

Retiraría el pronóstico automático tras dos semanas completas con costo de error de al menos 12,60, o de inmediato si el lote diario pierde su vigencia por una falla confirmada. Avisaría al responsable de Operaciones, a las coordinaciones zonales y al equipo de datos. Durante la pausa se usaría el reporte de la semana anterior validado por una persona, si esos datos están disponibles.
