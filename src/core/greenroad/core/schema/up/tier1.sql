/**************************************************************************************************************************
*
* Views
*
***************************************************************************************************************************/

------------------------------------------------------------
-- CO
------------------------------------------------------------
create or replace view tier1.co_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
      and table_name = '3-5'
      and tier = 1
      and pollutant_name = 'CO'
    order by table_row
);

------------------------------------------------------------
-- NMVOC
------------------------------------------------------------
create or replace view tier1.nmvoc_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
      and table_name = '3-5'
      and tier = 1
      and pollutant_name = 'NMVOC'
    order by table_row
);

------------------------------------------------------------
-- NOx
------------------------------------------------------------
create or replace view tier1.nox_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
      and table_name = '3-6'
      and tier = 1
      and pollutant_name = 'NOx'
    order by table_row
);

------------------------------------------------------------
-- PM2.5
------------------------------------------------------------
create or replace view tier1.pm_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
      and table_name = '3-6'
      and tier = 1
      and pollutant_name = 'TSP'
    order by table_row
);

------------------------------------------------------------
-- N2O
------------------------------------------------------------
create or replace view tier1.n2o_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-7'
    and tier = 1
    and pollutant_name = 'N2O'
    order by table_row
);

------------------------------------------------------------
-- NH3
------------------------------------------------------------
create or replace view tier1.nh3_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-7'
    and tier = 1
    and pollutant_name = 'NH3'
    order by table_row
);

------------------------------------------------------------
-- Pb
------------------------------------------------------------
create or replace view tier1.pb_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-10'
    and tier = 1
    and pollutant_name = 'Pb'
    order by table_row
);

------------------------------------------------------------
-- CO2 from lubricant
------------------------------------------------------------
create or replace view tier1.co2_lube_emissions as (
    select category_no,
           fuel_no,
           fg.pollutant_src_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value,
           value_lower,
           value_upper
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-13'
    and tier = 1
    and pollutant_name = 'CO2'
    order by table_row
);

------------------------------------------------------------
-- CO2
------------------------------------------------------------
create or replace view tier1.co2_emissions as (
    select distinct category_no,
                    fuel_no,
                    fg.pollutant_src_no,
                    category_name,
                    fuel_name,
                    pollutant_name,
                    unit_name,
                    value,
                    table_row
    from public.fact_guidebook as fg
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-12'
    and tier = 1
    and pollutant_name = 'CO2'
    order by table_row
);

------------------------------------------------------------
-- Fuel consumption g/km
------------------------------------------------------------
create or replace view tier1.fuel_consumption as (
    select category_no,
           fuel_no,
           category_name,
           fuel_name,
           pollutant_name,
           unit_name,
           value
    from public.fact_guidebook
        inner join dims.dim_table using(table_no)
        inner join dims.dim_sector using(sector_no)
        inner join dims.dim_pollutant using(pollutant_no)
        inner join dims.dim_fuel using(fuel_no)
        inner join dims.dim_category using(category_no)
        inner join dims.dim_unit using(unit_no)
    where sector_name = 'road transport'
    and table_name = '3-15'
    and tier = 1
    order by table_row
);
