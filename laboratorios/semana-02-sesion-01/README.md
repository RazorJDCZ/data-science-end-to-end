# Juan Diego Cadena, 329220

# Semana 2, Sesión 1: Formulación de problemas de negocio y métricas de éxito

> Objetivo: traducir el problema de negocio de tu proyecto propio en un problema de ciencia de datos con una métrica de éxito medible y un criterio de decisión explícito.

**Lectura previa de esta sesión:** ["Data Science: How to Frame the Business Problems as Machine-Learning Problems (Part I)"](https://vinaysays.medium.com/data-science-how-to-frame-the-business-problems-as-machine-learning-problems-part-i-f4c71993f147), Vinay Roy.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Lectura:

**¿Qué pasos sugiere el artículo antes de convertir un problema de negocio en un proyecto de machine learning?**

Primero aclaro objetivo, usuario y acción posible. Luego defino una variable observable, identifico los datos disponibles y comparo un enfoque sencillo con la solución que se propone.

**¿Por qué, según el artículo, a veces conviene preferir una solución basada en reglas simples en vez de un modelo?**

Una regla puede cubrir el caso con menor costo, explicación directa y facilidad para revertirla. Un modelo tiene sentido si su beneficio sobre esa referencia se puede medir.

## Ejercicio 1: un servicio de streaming

Enunciado: un servicio de streaming quiere reducir cuántos usuarios cancelan su suscripción cada mes.

**Respuesta 1, antes de ver la solución:** ¿qué predicción concreta usarías aquí, en una sola frase?

Estimar qué probabilidad tiene cada suscriptor activo de cancelar en los próximos 30 días.

**Respuesta 2:** si el umbral de decisión bajara de 70% a 30%, ¿a cuántos más usuarios se contactaría, y qué le pasaría al costo del equipo de retención?

Contactaría a quienes estén entre 30% y 70% con la convención de incluir el límite inferior. La cantidad exacta sale al contar esos puntajes. Subirían el volumen de contactos, el costo y la proporción potencial de contactos innecesarios.

**La formulación completa, tal como la resuelvo yo:**

Predicción de cancelación en 30 días con antigüedad, uso y pagos conocidos hoy. Compararía la retención incremental frente a un grupo sin contacto y descontaría el costo del incentivo. El umbral se elige con la capacidad del equipo y el beneficio esperado.

## Ejercicio 2: una universidad

Enunciado: una universidad quiere identificar a qué estudiantes ofrecerles tutoría académica antes de que abandonen la carrera.

**Respuesta 1, antes de ver la solución:** ¿qué dato hace falta aquí que no estaba disponible en el Ejercicio 1?

Hace falta saber qué se considera abandono y cuándo se confirmó, por ejemplo, no volver a matricularse descartando graduación o pausa autorizada. También importa tener consentimiento y acceso a registros académicos.

**Respuesta 2:** si el umbral de decisión fuera 90% en vez de 60%, ¿qué tipo de estudiante se quedaría sin tutoría que sí la necesitaba?

Se quedarían fuera estudiantes con un puntaje desde 60% hasta antes de 90%. Algunos podrían beneficiarse de la tutoría aunque el modelo no les asigne un riesgo extremo.

**La formulación completa, tal como la resuelvo yo:**

Usaría matrícula, asistencia y rendimiento disponibles antes del corte. Compararía permanencia y uso de tutoría frente a un grupo o convocatoria habitual. El umbral depende de cupos, con revisión de falsos negativos y acceso equitativo.

## Durante el ConcepTest

**Tu voto** (A, B o C):

Sin pregunta ni alternativas publicadas, queda registrada la conclusión conceptual.

**Tu razonamiento:**

Un umbral implica una acción y un costo. Lo elegiría con datos de validación y restricciones reales, y comprobaría la mejora en prueba.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

La discusión en pareja queda para la sesión presencial.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto. No hay una respuesta ya construida esta vez: defiende tu elección de umbral con una razón de negocio concreta.

**Respuesta:** ¿qué necesitas predecir exactamente? Debe ser un evento o valor concreto y medible, no el objetivo de negocio completo.

Estimar el número de emergencias en cada cantón tres días después de cerrar el día de emisión.

**Datos:** ¿qué datos necesitas para esa predicción? ¿Existen ya, o hay que conseguirlos?

Usaría la OBT pública agregada, conteos recientes, rezagos y calendario. Ya hay una muestra local de abril a septiembre de 2026. Capacidad por turno y tiempos de respuesta todavía requieren datos de operación.

**Métrica de éxito:** ¿cómo medirás si el proyecto funcionó? Debe ser verificable con datos existentes, idealmente con un punto de comparación (grupo de control o línea base).

Mediría MAE y error ponderado dando doble peso a faltantes frente a copiar el mismo día de la semana anterior. En un piloto verificaría horas extra y turnos con déficit de capacidad.

**Umbral de decisión:** ¿en qué punto esa predicción se convierte en una acción? ¿Por qué ese punto y no otro? Nombra qué tipo de error (falsa alarma o caso no detectado) es cuesta más caro a tu proyecto.

Una predicción superior al percentil 90 histórico de su cantón y día de semana abre revisión humana. El corte reserva atención para picos, y perder un pico puede dejar a una zona con pocos recursos. Lo calibraría según cupo y falsos negativos en un piloto.


## Antes de la próxima sesión

Pregunta: ya tienes una predicción concreta y una métrica medible, ¿pero es realista conseguir esos datos, y hay evidencia de que el negocio va a actuar sobre esa predicción?

Hay historial suficiente para un prototipo. Para pasar a operación habría que acordar con coordinación quién revisa la alerta, con qué frecuencia y qué acción puede tomar con los recursos disponibles.
