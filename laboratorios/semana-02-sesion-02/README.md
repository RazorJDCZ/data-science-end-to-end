# Juan Diego Cadena, 329220

# Semana 2, Sesión 2: Diseño de proyectos, viabilidad, riesgos y gestión de expectativas

> Objetivo de la sesión: evaluar la viabilidad técnica y de negocio de tu proyecto propio, e identificar al menos dos riesgos que podrían invalidar tus supuestos, antes de invertir en su desarrollo.

**Lectura previa de esta sesión:** ["Assessing the Feasibility of Research and Data Science Projects"](https://towardsdatascience.com/assessing-the-feasibility-of-research-and-data-science-projects-dcd8fe3215ae/), Towards Data Science.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Antes de la sesión, responde por tu cuenta a partir de la lectura previa:

**¿Qué es el ORA Score y qué dos probabilidades combina?**

Es una evaluación estructurada de la probabilidad de éxito. Combina la probabilidad de que la solución funcione técnicamente y la de que aporte valor en su contexto de uso.

**¿Por qué evaluar solo la viabilidad técnica no alcanza para aprobar un proyecto?**

Un modelo preciso puede quedar sin uso si el resultado llega tarde, nadie tiene capacidad para actuar o el cambio no compensa sus costos.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere reducir el spam que llega a la bandeja de entrada de sus usuarios.

**Respuesta 1, antes de ver la solución:** con lo que sabes de viabilidad técnica y de negocio, ¿qué predicción y qué datos usarías aquí?

Probabilidad de que un correo entrante sea spam. Usaría señales de remitente y contenido disponibles al ingresar, más reportes o revisiones como etiquetas.

**Respuesta 2:** aunque este proyecto parece sencillo y viable, ¿qué riesgo le pondrías?

Una campaña nueva puede cambiar los patrones. También hay riesgo de bloquear correos urgentes legítimos, que deben poder recuperarse.

**La formulación completa, tal como la resuelvo yo:**

Técnica: hay ejemplos y el resultado puede medirse con precisión y recall. Negocio: ayuda si reduce tiempo de revisión y mantiene baja la pérdida de correo legítimo. Riesgos: adaptación de atacantes y etiquetas sesgadas por lo que hoy denuncian los usuarios.

## Ejercicio 2: una cadena de clínicas dentales

Enunciado: una cadena de clínicas dentales quiere que un sistema recomiende automáticamente qué tratamiento ofrecer a cada paciente, a partir de su historial.

**Respuesta 1, antes de ver la solución:** comparado con el filtro de spam del Ejercicio 1, ¿qué esperas que sea más difícil de conseguir en este caso?

Datos clínicos autorizados, comparables y con seguimiento para saber qué tratamientos produjeron buenos resultados. El sistema necesita conocer contraindicaciones y consentimiento.

**Respuesta 2:** ¿qué podría salir mal con la forma en que se entrenó este sistema, si solo se probó en una sucursal?

Una sucursal puede tener otra población, equipos, profesionales o protocolos. El desempeño interno puede ocultar errores en otras sedes.

**La formulación completa, tal como la resuelvo yo:**

Técnica: empezaría por una ayuda a la revisión con validación por sede y por fecha. Negocio: solo con supervisión odontológica, permisos y trazabilidad. Riesgos: recomendaciones fuera de protocolo y pacientes de otras sedes subrepresentados.

## Durante la discusión socrática: el caso IBM Watson for Oncology y Stitch Fix

**Pregunta de apertura:** ¿a cuál de los dos casos (Watson o Stitch Fix) se parece más el riesgo de generalización que identificaste en el Ejercicio 2?

Watson se parece más por la diferencia entre pruebas controladas y pacientes o prácticas reales. Stitch Fix también recuerda que la acción humana y la retroalimentación importan.

**Tu voto** (A, B, C o D):

El material no incluye las opciones del voto. Mi análisis compara los casos por el efecto de validar fuera del entorno original.

**Tu razonamiento:**

Validaría por clínica y por período, con revisión profesional de recomendaciones que puedan ocasionar daño.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Queda el contraste en clase. En mi análisis individual, un buen promedio no sustituye una validación por sede.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto propio. No hay una respuesta ya construida esta vez.

### Paso 1: premortem cruzado en pareja (6 minutos)

Hazle a tu compañero, sobre su proyecto, exactamente esta pregunta, y anota lo que responda. Después, cambien de rol.

> "Estamos en la semana 16 del semestre. Tu proyecto no funcionó: nadie lo usa, o los resultados no fueron los esperados. ¿Qué fue lo que pasó?"

Respuesta de tu compañero sobre tu proyecto:

Premortem individual: el cierre llega incompleto y la guardia recibe predicciones cuando ya cerró los turnos. También puede fallar si el tablero da alertas sin un responsable que pueda autorizar refuerzos.

### Paso 2: Canvas de Viabilidad y Riesgos (6 minutos, individual)

Llena la plantilla completa: [`plantilla-canvas-viabilidad-riesgos.md`](./plantilla-canvas-viabilidad-riesgos.md). Copia el archivo con el nombre `canvas-<tu-nombre>.md` en esta misma carpeta antes de llenarlo. Si tu profesor pidió usar el tablero de Miro del curso en vez de este archivo, llena ahí las mismas siete secciones.

Incluye al menos dos riesgos, cada uno con el supuesto concreto que rompe (no una descripción genérica).

**Entregable:** [Canvas de viabilidad y riesgos del ECU 911](canvas-juan-diego-cadena.md). Usa la respuesta del premortem del Paso 1 como punto de partida.

### Paso 3: intercambio final (3 minutos)

Intercambia tu canvas con tu pareja. Anota una pregunta o una duda sobre el suyo:

Pregunta para el intercambio: ¿quién toma la decisión con la predicción y qué recursos tiene para actuar si la señal es correcta?

## Antes de la próxima sesión

El Canvas que llenaste hoy es la base directa del **PSet 1: Propuesta del proyecto y su ambiente** (ver `psets/pset-01/`), que se asigna al cierre de esta sesión.

Pregunta: si tu proyecto es viable y ya conoces sus riesgos principales, ¿por qué un notebook que funciona perfecto en mi laptop podría fallar por completo en la tuya?

Puede tener otras versiones de Python, dependencias del sistema, ruta de archivos o codificación. Un entorno definido y un comando de arranque reproducible reducen esas diferencias.
