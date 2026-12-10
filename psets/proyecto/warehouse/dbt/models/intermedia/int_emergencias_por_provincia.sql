select provincia, fecha, sum(n_emergencias)::bigint as emergencias
from {{ ref('stg_emergencias') }}
group by provincia, fecha
