-- Convert and insert pre calculated emissions into fact table
with sector as (
    select sector_no
    from dims.dim_sector
    where sector_name = 'road transport'
), guidebook as (
    select fg.*, table_name
    from public.fact_guidebook as fg
        inner join sector using (sector_no)
        inner join dims.dim_table using (table_no)
), unit as (
    select unit_no
    from dims.dim_unit
    where unit_name = 'g/km'
), fuel_consumption as (
    select category_no,
           fuel_no,
           value
    from guidebook
    where table_name = '3-15'
)
insert into public.fact_tier1 (
    batch_no,
    fuel_no,
    unit_no,
    pollutant_no,
    category_no,
    pollutant_src_no,
    mean_val,
    min_val,
    max_val
)
select %(batch)s as batch_no,
       fuel_no,
       unit.unit_no,
       pollutant_no,
       category_no,
       pollutant_src_no,
       (gb.value / 1000) * fc.value as value,
       (gb.value_lower / 1000) * fc.value as value_lower,
       (gb.value_upper / 1000) * fc.value as value_upper
from guidebook as gb
    inner join fuel_consumption as fc using (fuel_no, category_no)
    cross join unit
where tier = 1 and table_name in ('3-5', '3-6', '3-7', '3-8', '3-9', '3-10', '3-13');


-- Calculate and insert CO2 emissions into fact table
with sector as (
    select sector_no
    from dims.dim_sector
    where sector_name = 'road transport'
), guidebook as (
    select fg.*, table_name
    from public.fact_guidebook as fg
        inner join sector using (sector_no)
        inner join dims.dim_table using (table_no)
), unit as (
    select unit_no
    from dims.dim_unit
    where unit_name = 'g/km'
), fuel_consumption as (
    select category_no,
           fuel_no,
           value
    from guidebook
    where table_name = '3-15'
)
insert into public.fact_tier1 (
    batch_no,
    fuel_no,
    unit_no,
    pollutant_no,
    category_no,
    pollutant_src_no,
    mean_val,
    min_val,
    max_val
)
select distinct %(batch)s as batch_no,
                fuel_no,
                unit.unit_no,
                pollutant_no,
                fc.category_no,
                pollutant_src_no,
                gb.value * fc.value as value,
                0 as value_lower,
                0 as value_upper
from guidebook as gb
    inner join fuel_consumption as fc using (fuel_no)
    cross join unit
where tier = 1 and table_name = '3-12'
order by fuel_no, category_no;