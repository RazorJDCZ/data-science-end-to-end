# Juan Diego Cadena, 329220

# Semana 1, Sesión 2: Ciclo de vida de un proyecto de ciencia de datos

> Objetivo: describir las fases del ciclo de vida de un sistema de ciencia de datos y ubicar, en un caso real, en qué fase se originó una falla del proyecto.

**Lectura previa de esta sesión:** ["Machine Learning vs Traditional Software Development"](https://billcrichmond.medium.com/machine-learning-vs-traditional-software-development-96923dc5ffbc), Bill Richmond.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 1: Overview of Machine Learning Systems (Chip Huyen).

## Antes de empezar

Lectura:

**Según el artículo, ¿en qué se diferencia construir un sistema de machine learning de construir software tradicional?**

Las reglas de un programa tradicional se escriben explícitamente. En aprendizaje supervisado, el equipo aporta ejemplos con la salida esperada y un algoritmo ajusta el modelo. Luego hay que comprobar cómo funciona con datos nuevos.

**¿Qué fase necesita un proyecto de machine learning que no existiría si el mismo sistema se construyera con reglas escritas a mano?**

El entrenamiento y la evaluación sobre ejemplos que el modelo no vio. Un sistema de reglas también requiere pruebas, pero no ajusta un modelo a partir de etiquetas.

## Las siete fases del ciclo de vida

Anota, en una frase, qué implica cada fase mientras se explica:

1. Formular el problema: Identificar quién decide y qué resultado espera.
2. Conseguir y preparar los datos: Conseguir datos y etiquetas y revisar sus límites.
3. Construir features: Crear variables útiles y disponibles al decidir.
4. Desarrollar y evaluar el modelo: Entrenar y comparar contra una referencia.
5. Desplegar: Poner la solución donde se toma la decisión.
6. Monitorear: Medir calidad y utilidad con el tiempo.
7. Comunicar: Explicar resultados y límites a quien decide.

**¿Qué significa que el ciclo sea iterativo? Da un ejemplo de una fase que regresa a otra.**

Si el modelo pierde precisión en un grupo, vuelvo a revisar los datos de ese grupo y repito la evaluación con una muestra adecuada.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere construir un filtro de spam.

**Respuesta 1, antes de ver la solución:** ¿qué datos necesita este proyecto, y de dónde sale la etiqueta "spam" o "no spam" de cada correo?

Necesitaría metadatos del mensaje, contenido tratado con permisos y ejemplos revisados. Las marcas de usuarios sirven como etiquetas iniciales y se verificarían con revisión humana.

**Respuesta 2:** de las siete fases, ¿cuál crees que es la más fácil de subestimar en este proyecto? ¿Por qué?

Monitoreo. Los remitentes cambian sus estrategias y bloquear un correo legítimo puede ser más grave que dejar pasar un mensaje no deseado.

**Las siete fases, tal como las resuelvo yo:**

Defino reducir spam en la bandeja, preparo etiquetas, extraigo señales disponibles al recibir el correo, entreno y comparo contra reglas, despliego con carpeta de spam reversible, vigilo falsos positivos y comunico cómo rescatar o reportar un mensaje.

## Ejercicio 2: Zillow Offers

Enunciado: Zillow, la plataforma inmobiliaria más grande de Estados Unidos, operó Zillow Offers, un negocio en el que un algoritmo compraba casas directamente a sus dueños, a un precio calculado por el propio modelo, para revenderlas después con margen. El 2 de noviembre de 2021, Zillow anunció el cierre total del negocio: una pérdida de 304 millones de dólares en un solo trimestre, 9,680 casas compradas en ese trimestre que ya no podía revender al precio esperado, y el despido de 2,000 empleados.

**Respuesta 1, antes de ver la solución:** el modelo funcionó lo suficientemente bien como para escalar el negocio a miles de compras antes de fallar. ¿Qué te dice eso sobre si la falla estuvo en la fase de desarrollo del modelo?

El volumen de compras demuestra que se usó el sistema. Para separar un error de evaluación de uno operativo necesito ver qué escenarios se probaron, cómo se midió el margen y si la empresa podía absorber el inventario.

**Respuesta 2:** ¿en qué fase ubicas el origen de la falla? Nombra el hecho del caso que sostiene tu respuesta.

Ubico el mayor riesgo en el despliegue y los límites operativos: el caso documenta 9.680 compras durante el trimestre en que se registró la pérdida. Una estimación incierta se convirtió en muchas compras que ya no podían revertirse.

**El recorrido completo, tal como lo resuelvo yo:**

Formuló un negocio de compra y reventa con margen. Usó información de propiedades y estimaciones de reventa. El caso no detalla las features ni la validación. Desplegó el precio como decisión de compra, acumuló inventario y comunicó el cierre el 2 de noviembre de 2021. Habría ligado el monitoreo del error al margen y al tiempo de reventa.

## Durante el ConcepTest

**Tu voto** (A, B, C o D):

El enunciado y las alternativas del ConcepTest no están disponibles en el repositorio.

**Tu razonamiento:**

Separaría calidad de predicción de impacto de negocio. Incluso un error moderado puede ser grave si la decisión compra miles de casas sin un límite de exposición.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Registro individual. La comparación de votos corresponde a la discusión de clase.

## Ejercicio 3: mapear un caso al ciclo de vida

En pareja. Cada pareja recibe uno de estos tres casos:

- [Caso A: la herramienta de reclutamiento de Amazon](./casos/caso-a-amazon-reclutamiento.md)
- [Caso B: Google Flu Trends](./casos/caso-b-google-flu-trends.md)
- [Caso C: el modelo de sepsis de Epic](./casos/caso-c-epic-sepsis.md)

Copia [`mapa-ciclo-de-vida.md`](./mapa-ciclo-de-vida.md) en esta misma carpeta con el nombre `mapa-<tu-nombre>.md` y llénalo con tu pareja a partir de los hechos del caso. Cada uno sube su propio archivo a su fork.

**Entregable:** [Mapa del ciclo de vida de Google Flu Trends](mapa-juan-diego-cadena.md).

El criterio es el mismo de la diapositiva 12: ubicar un evento en una fase exige señalar el hecho del caso que lo sostiene (una fecha, una cifra, una decisión documentada). Si no hay un hecho que lo sostenga, escríbelo como hipótesis, no como mapeo.

## Antes de la próxima sesión

Pregunta: si la falla de Zillow estuvo en cómo se vigiló el problema de negocio y no en el modelo en sí, ¿qué tendría que haber estado definido desde el principio del proyecto para detectar el problema antes de que costara 304 millones de dólares?

Fijaría límites de inventario, días sin vender, pérdida esperada y error por mercado. Un dueño del proceso pausaría compras si se supera el límite.
