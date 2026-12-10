# Canvas de viabilidad y riesgos

**Proyecto:** demanda de emergencias ECU 911. **Estudiante:** Juan Diego Cadena, 329220. **Sesión:** semana 2.2.

1. **Problema y usuario.** Dar a la coordinación zonal una referencia de carga con tiempo para organizar personal y vehículos.
2. **Predicción.** Estimar al cierre del día t el número de emergencias de cada cantón para t+3.
3. **Datos.** Tengo los conteos históricos, calendarios y rezagos en la muestra pública de seis meses. Falta confirmar acceso operativo a la ingestión diaria en vivo y a la capacidad por turno. Habría que registrar cuándo se revisó una señal y qué acción se tomó durante un piloto.
4. **Acción.** Revisar el plan de turnos y recursos de los cantones cuya demanda prevista supera su referencia habitual.
5. **Juicio.** El tablero prioriza revisiones. Operaciones decide con capacidad disponible y confirmaciones zonales. Cada intervención queda registrada.
6. **Resultado.** Comparar la fracción de turnos con faltantes de recursos y las horas extra frente al proceso habitual, primero en paralelo y con condiciones comparables. El error del pronóstico es una métrica de diagnóstico.
7. **Riesgos.** (a) El conteo de cierre llega con retraso y rompe el supuesto de disponibilidad a t. Medir hora y cobertura por lote. El riesgo es alto porque una estimación a destiempo pierde utilidad. (b) Los picos de fiestas locales rompen el supuesto de continuidad semanal. Separar feriados y cantones en la evaluación. El riesgo es alto donde no hay recursos de respaldo. (c) Una mejora del error puede no cambiar el plan si no hay unidades disponibles. Registrar acciones y restricciones durante el piloto.
