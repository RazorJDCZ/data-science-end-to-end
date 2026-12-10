# Propuesta para probar el pronóstico de emergencias ECU 911

Juan Diego Cadena, 329220

## 1. Problema y métrica de éxito

Una coordinación zonal tiene que decidir con anticipación cómo repartir turnos, personal y vehículos. La carga de emergencias cambia por cantón y calendario. Propongo estimar el volumen a tres días y usarlo para revisar el plan actual. En la prueba técnica se compara contra usar el conteo del mismo día de la semana anterior, con error absoluto y doble penalización a faltantes. En un piloto se medirían turnos con déficit y horas extra. Aún no hay una estimación de ahorro ni evidencia prospectiva.

## 2. Viabilidad técnica

La salida es un conteo para cada par cantón y fecha objetivo. Al cerrar el día t usamos historial y calendario de t+3. El archivo agregado local contiene 40.992 filas de 224 cantones entre abril y septiembre de 2026, con 1.642.741 eventos contados. El pipeline de ingesta, limpieza y DuckDB reproduce las filas y sus totales. La evaluación del bosque en cuatro semanas completas fuera del entrenamiento dio un MAE de 5,23 contra 6,09 para la regla de la semana anterior. Falta acceso confirmado a los cierres reales de operación y a los registros de capacidad por turno. [Datos y reproducción](../README.md) · [Evaluación y escenarios](monitoreo.md).

## 3. Viabilidad de uso

El tablero muestra el conteo y permite priorizar una revisión cuando supera el nivel histórico del cantón. La coordinación confirma la señal con la guardia zonal y con los recursos disponibles. Operaciones registra la hora de emisión y qué habría decidido con la regla y con el modelo. Propongo cuatro semanas de comparación en paralelo, con revisión semanal por zona. La revisión inicial no cambia asignaciones.

## 4. Riesgos y pedido

- **Lotes tardíos o incompletos.** Solo es útil si el cierre llega a tiempo y cubre los cantones esperados. Hay que registrar cobertura y tiempo de carga y volver a la referencia habitual ante una falla.
- **Picos por fiestas o eventos locales.** El promedio histórico puede esconder degradaciones por zona. La simulación de un cambio futuro elevó el error aunque las distribuciones de entrada se mantuvieron. Hay que medir por cantón y semana y mantener revisión humana.
- **Falta de capacidad para responder.** Un error menor no garantiza una mejor operación si no hay unidades disponibles. El piloto debe registrar las decisiones y restricciones.

Pido acceso de solo lectura a cierres y datos agregados por turno, un responsable de Operaciones y autorización para comparar cuatro semanas en paralelo. Al cierre se decide si pasar a un piloto con revisión humana.
