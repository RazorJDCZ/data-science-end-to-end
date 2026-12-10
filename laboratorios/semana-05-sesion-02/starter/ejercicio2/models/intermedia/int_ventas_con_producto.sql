select v.id_venta, v.fecha, p.categoria, v.unidades * p.precio as monto
from {{ ref('stg_ventas') }} as v
join {{ ref('stg_productos') }} as p using (id_producto)
