create temporary table emissions(
    fuel_no          int      not null,
    unit_no          int      not null,
    pollutant_no     int      not null,
    category_no      smallint not null,
    tech_no          smallint not null,
    cat_size_no      smallint not null,
    pollutant_src_no smallint not null,
    value            float8
);

-- Insert precalculated data into emissions table
insert into emissions(
    fuel_no,
    unit_no,
    pollutant_no,
    category_no,
    tech_no,
    cat_size_no,
    pollutant_src_no,
    value
)
select fuel_no,
       unit_no,
       pollutant_no,
       category_no,
       tech_no,
       cat_size_no,
       pollutant_src_no,
       value
from fact_guidebook
    inner join dims.dim_table using (table_no)
    inner join dims.dim_sector using (sector_no)
where tier = 2
  and table_name in ('3-17', '3-18', '3-19', '3-20',
                     '3-21', '3-22', '3-23', '3-24',
                     '3-25', '3-26')
  and sector_name = 'road transport'
order by table_name, table_row;


-- Calculate CO2 and insert into emissions table
with sector  as (
    select sector_no
    from dims.dim_sector
    where sector_name = 'road transport'
), unit as (
    select unit_no
    from dims.dim_unit
    where unit_name = 'g/km'
), pollutant as (
    select pollutant_no
    from dims.dim_pollutant
    where pollutant_name = 'CO2'
), pollutant_src as (
    select src_no as pollutant_src_no
    from dims.dim_pollutant_src
    where src_name = 'fuel'
), fc_table as (
    select table_no
    from dims.dim_table
    where table_name = '3-27'
), emission_factors as (
    with table_data as (
        select distinct fuel_no,
                        value
        from fact_guidebook
        inner join sector using (sector_no)
        inner join dims.dim_table using (table_no)
        where table_name = '3-12'
    )
    select * from table_data
-- Add new fuel type "hybrid petrol"
    union

    select fuel_no,
           (select value
            from table_data
                inner join  dims.dim_fuel using (fuel_no)
            where fuel_name = 'petrol') as value
    from dims.dim_fuel
    where fuel_name = 'hybrid petrol'
)
insert into emissions (
    fuel_no,
    unit_no,
    pollutant_no,
    category_no,
    tech_no,
    cat_size_no,
    pollutant_src_no,
    value
)
select fuel_no,
       unit_no,
       pollutant.pollutant_no,
       category_no,
       tech_no,
       cat_size_no,
       pollutant_src.pollutant_src_no,
       fg.value * ef.value as value
from public.fact_guidebook as fg
    inner join sector using (sector_no)
    inner join fc_table using (table_no)
    inner join unit using (unit_no)
    inner join emission_factors as ef using (fuel_no)
    cross join pollutant_src
    cross join pollutant;

-- Insert emission data into fact table
insert into public.fact_tier2 (
    batch_no,
    fuel_no,
    category_no,
    tech_no,
    cat_size_no,
    co,
    nmvoc,
    nox,
    n2o,
    nh3,
    pb,
    co2,
    co2_lube,
    pm2_5,
    o_phenylenepyrene,
    benzo_k_fluoranthene,
    benzo_b_fluoranthene,
    benzo_a_pyrene
)
select %s as batch_no,
       fuel_no,
       category_no,
       tech_no,
       cat_size_no,
       max(value) filter ( where pollutant_name = 'CO') as co,
       max(value) filter ( where pollutant_name = 'NMVOC') as nmvoc,
       max(value) filter ( where pollutant_name = 'NOx') as nox,
       max(value) filter ( where pollutant_name = 'N2O') as n2o,
       max(value) filter ( where pollutant_name = 'NH3') as nh3,
       max(value) filter ( where pollutant_name = 'Pb') as pb,
       max(value) filter ( where pollutant_name = 'CO2' and src_name = 'fuel') as co2,
       max(value) filter ( where pollutant_name = 'CO2' and src_name = 'lubricant oil') as co2_lube,
       max(value) filter ( where pollutant_name = 'PM2.5') as pm2_5,
       max(value) filter ( where pollutant_name = 'Indeno(1,2,3-cd)pyrene') as o_phenylenepyrene,
       max(value) filter ( where pollutant_name = 'Benzo(k)fluoranthene') as benzo_k_fluoranthene,
       max(value) filter ( where pollutant_name = 'Benzo(b)fluoranthene') as benzo_b_fluoranthene,
       max(value) filter ( where pollutant_name = 'Benzo(a)pyrene') as benzo_a_pyrene
from emissions
    inner join dims.dim_pollutant using (pollutant_no)
    inner join dims.dim_pollutant_src on src_no = pollutant_src_no
group by category_no, fuel_no, cat_size_no, tech_no;