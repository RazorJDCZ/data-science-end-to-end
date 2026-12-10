# Mapa del ciclo de vida · Google Flu Trends

**Caso B.** Juan Diego Cadena, 329220. Análisis individual con los hechos del caso.

| Fase | Qué hizo el equipo | Hecho que sostiene el análisis |
|---|---|---|
| Formular | Estimó la proporción semanal de visitas por síntomas de influenza para reducir la espera del reporte. | El dato de los CDC llegaba con unas dos semanas de retraso. |
| Conseguir datos | Usó frecuencia de búsquedas y datos históricos de los CDC. | Comparó alrededor de 50 millones de términos con 1.152 datos históricos. |
| Construir features | Seleccionó frecuencias de términos y depuró coincidencias estacionales. | El modelo usó 45 términos; el caso menciona el descarte de búsquedas de baloncesto escolar. |
| Desarrollar y evaluar | Ajustó un modelo que concordara con el historial. | La primera versión no detectó H1N1 en 2009 y fue actualizada. El caso no especifica el esquema de validación original. |
| Desplegar | Publicó estimaciones anticipadas de influenza. | Lanzamiento en 2008 y fin de publicación en agosto de 2015. |
| Monitorear | La serie pudo contrastarse con los reportes tardíos de los CDC. El caso no documenta una alerta interna. | Sobreestimó 100 de 108 semanas entre 2011 y 2013. |
| Comunicar | Publicó estimaciones y anunció cambios. | Anuncio de cambios en octubre de 2013; los términos del modelo no se publicaron. |

**Diagnóstico.** El problema se originó en la selección de variables sensibles a la estacionalidad y a cambios en el buscador. En 2011 y 2012 entraron sugerencias y posibles diagnósticos que podían cambiar las búsquedas. El sesgo se detectó al comparar las cifras publicadas con los CDC. Un control semanal contra el último dato conocido de los CDC habría mostrado antes cuándo la línea base ganaba. Regresaría a evaluación para usar temporadas completas fuera de entrenamiento y medir el error durante epidemias atípicas.

[Hechos y fuentes del caso](casos/caso-b-google-flu-trends.md).
