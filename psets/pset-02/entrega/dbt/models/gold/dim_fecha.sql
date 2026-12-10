-- =============================================================================
-- GOLD.DIM_FECHA — 1 fila = 1 día calendario.
-- El horizonte se calcula en cada build: desde el inicio del primer año con
-- datos hasta el mayor entre el fin del año actual y la última fecha + 7 días.
-- Así las features conocidas t+3/t+7 no dependen de una fecha fija en el código.
-- =============================================================================

with limites as (

    select
        date_from_parts(year(min(fecha)), 1, 1) as fecha_desde,
        greatest(
            last_day(current_date(), 'year'),
            dateadd(day, 7, max(fecha))
        ) as fecha_hasta
    from {{ ref('emergencias') }}

),

dias as (

    select dateadd(day, row_number() over (order by seq4()) - 1, l.fecha_desde) as fecha
    from limites l
    cross join table(generator(rowcount => 36525))
    qualify fecha <= l.fecha_hasta

),

feriados as (

    select * from {{ ref('feriados_ecuador') }}

)

select
    d.fecha,
    year(d.fecha)                                   as anio,
    quarter(d.fecha)                                as trimestre,
    month(d.fecha)                                  as mes,
    to_char(d.fecha, 'YYYY-MM')                     as periodo,
    day(d.fecha)                                    as dia_mes,
    dayofweekiso(d.fecha)                           as dia_semana,      -- 1 = lunes ... 7 = domingo
    decode(dayofweekiso(d.fecha), 1, 'Lunes', 2, 'Martes', 3, 'Miércoles', 4, 'Jueves',
                                  5, 'Viernes', 6, 'Sábado', 7, 'Domingo') as nombre_dia,
    dayofweekiso(d.fecha) >= 6                      as es_fin_de_semana,
    f.fecha is not null                             as es_feriado,      -- día de descanso obligatorio nacional
    f.nombre_feriado,
    {{ es_periodo_anomalo("to_char(d.fecha, 'YYYY-MM')") }}  as es_periodo_anomalo

from dias d
left join feriados f on d.fecha = f.fecha
