select
    cod_canton || '/' || cast(fecha as varchar) as canton_dia,
    cod_canton,
    fecha,
    provincia,
    n_emergencias
from {{ source('raw', 'emergencias_raw') }}
