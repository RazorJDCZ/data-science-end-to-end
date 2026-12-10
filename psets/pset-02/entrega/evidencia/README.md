# Evidencia de ejecución final

Ejecución realizada el 3 de octubre de 2026 con la misma cuenta, usuario,
contraseña, rol y warehouse de `psets/pset_2/.env`. Ningún secreto fue copiado a
esta carpeta.

## Resultado

- Docker Compose levantó Postgres, Kestra, Spark master y un worker. Los
  contenedores de inicialización y dbt terminaron correctamente con código 0.
- Los siete flows de Kestra y los archivos de namespace se desplegaron.
- `dbt debug` validó la conexión a Snowflake.
- El backfill completo `2021-07..2026-08` terminó en `SUCCESS` en 6m33s:
  62 de 62 meses correctos, sin warnings ni fallos.
- dbt terminó con `PASS=39 WARN=0 ERROR=0 SKIP=0`: son 4 modelos, 33 tests y
  2 seeds (39 nodos ejecutados, no 39 tests).
- Spark creó la OBT histórica con 422.912 filas y pasó sus siete validaciones.
- Reconciliación final: 17.680.253 filas Bronze/Silver; 17.678.093 emergencias
  válidas en Gold/OBT; 422.912 filas Gold/OBT; fecha máxima 2026-08-31.
- La segunda carga de agosto mantuvo exactamente 280.867 filas, demostrando
  idempotencia.

Ejecución principal de Kestra: `4ufw80ylTJ6l5Gl0NhnZ3C`.

## Aislamiento de la base

El primer intento contra `PSET2_DB` detectó una colisión real con la tabla del
pset anterior: faltaban las columnas `_PERIODO` y `_CARGADO_EN`. `load_bronze`
realizó tres intentos antes de fallar. Para no alterar ni borrar datos anteriores,
se creó `PSET2_FINAL_DB` con las mismas credenciales y se repitió allí el pipeline.
El único archivo temporal que aquel intento dejó en el stage antiguo fue retirado;
no se modificaron tablas ni datos permanentes de `PSET2_DB`.

La sesión actual de Kestra y Spark apunta a `PSET2_FINAL_DB`. Si se recrean los
contenedores, debe conservarse ese override no secreto:

```powershell
$env:SNOWFLAKE_DATABASE='PSET2_FINAL_DB'
docker compose --env-file .env.example --env-file ../pset_2/.env up -d
```

## Evidencia principal

- `03_kestra_init.txt`: despliegue de los siete flows y namespace files.
- `04_dbt_debug.txt`: conexión validada, con identificadores sensibles ocultos.
- `12_idempotencia_conteo.txt`: conteo igual antes y después de la recarga.
- `16_reintentos_y_colision_esquema.json`: tres intentos y causa del primer fallo.
- `20_backfill_historico_resultado.json`: estados, duración y reconciliación final.
- `21_dbt_historico_resumen.txt`: `PASS=39`, sin warnings ni errores.
- `22_spark_historico_resumen.txt`: siete validaciones y escritura final de OBT.
- `23_backfill_meses.csv`: los 62 meses con sus IDs y estado `SUCCESS`.
- `24_limpieza_stage_pset_original.txt`: retiro verificado del archivo temporal.
- `25_redeploy_final.txt`: redeploy de flows, dbt y Spark tras el cierre técnico.
- `27_transform_horizonte_resultado.json`: transformación final con calendario dinámico.
- `28_dim_fecha_dinamica.txt`: rango y conteo verificados de `GOLD.DIM_FECHA`.
- `17_contenedores_final.txt` y `18_spark_cluster.json`: infraestructura activa.

## Cierre de pendientes

1. `PSET2_FINAL_DB` quedó documentada como base aislada de validación; el proyecto
   limpio sigue tomando el nombre desde `SNOWFLAKE_DATABASE`.
2. `dim_fecha` quedó dinámica y la transformación posterior terminó en `SUCCESS`.
