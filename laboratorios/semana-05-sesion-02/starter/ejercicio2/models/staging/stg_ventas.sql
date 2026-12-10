-- El duplicado es exacto. Unique sigue detectando un id con valores distintos.
select distinct id_venta, fecha, id_producto, unidades
from raw_ventas
