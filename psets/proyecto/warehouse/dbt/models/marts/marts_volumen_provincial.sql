select provincia, sum(emergencias)::bigint as emergencias
from {{ ref('int_emergencias_por_provincia') }}
group by provincia
