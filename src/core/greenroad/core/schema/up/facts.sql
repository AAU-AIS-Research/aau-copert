/**************************************************************************************************************************
*
* Fact Tables
*
***************************************************************************************************************************/

------------------------------------------------------------
-- Fact Guidebook
------------------------------------------------------------
create table if not exists public.fact_guidebook(
    guidebook_no     serial   primary key,
    batch_no         int      not null,
    sector_no        int      not null     references dims.dim_sector(sector_no),
    fuel_no          int      not null     references dims.dim_fuel(fuel_no),
    table_no         int      not null     references dims.dim_table(table_no),
    unit_no          int      not null     references dims.dim_unit(unit_no),
    pollutant_no     int      not null     references dims.dim_pollutant(pollutant_no),
    pollutant_src_no int      not null     references dims.dim_pollutant_src(src_no),
    ref_no           int      not null     references dims.dim_ref(ref_no),
    category_no      smallint not null     references dims.dim_category(category_no),
    tier_type_no     smallint not null     references dims.dim_tier_type(type_no),
    tech_no          smallint not null     references dims.dim_technology(tech_no),
    cat_size_no      smallint not null     references dims.dim_cat_size(cat_size_no),
    tier             smallint not null,
    table_row        int,
    value            float8,
    value_lower      float8,
    value_upper      float8
);
create index if not exists fact_guidebook_batch_no_idx on public.fact_guidebook(batch_no);


------------------------------------------------------------
-- Fact Hot Emissions Parameters (HEP)
------------------------------------------------------------
create table if not exists public.fact_hot_emission_params(
    hep_no               serial   primary key,
    batch_no             int      not null,
    fuel_no              int      not null  references dims.dim_fuel(fuel_no),
    compatible_fuel_no   int      not null  references dims.dim_fuel(fuel_no),
    pollutant_no         int      not null  references dims.dim_pollutant(pollutant_no),
    unit_no              int      not null  references dims.dim_unit(unit_no),
    category_no          smallint not null  references dims.dim_category(category_no),
    cat_size_no          smallint not null  references dims.dim_cat_size(cat_size_no),
    tech_no              smallint not null  references dims.dim_technology(tech_no),
    eng_tech_no          smallint not null  references dims.dim_engine_tech(eng_tech_no),
    traffic_mode_no      smallint not null  references dims.dim_traffic_mode(traffic_mode_no),
    min_speed            smallint,
    max_speed            smallint,
    load                 float4,
    road_slope           float8,
    alpha                float8,
    beta                 float8,
    gamma                float8,
    delta                float8,
    epsilon              float8,
    zeta                 float8,
    eta                  float8,
    reduction_factor     float8,
    bio_reduction_factor float8,
    value                float8
);

------------------------------------------------------------
-- Fact Tier 1
------------------------------------------------------------
create table if not exists public.fact_tier1(
    tier1_no         serial             primary key,
    batch_no         int      not null,
    fuel_no          int      not null  references dims.dim_fuel(fuel_no),
    unit_no          int      not null  references dims.dim_unit(unit_no),
    pollutant_no     int      not null  references dims.dim_pollutant(pollutant_no),
    category_no      smallint not null  references dims.dim_category(category_no),
    pollutant_src_no smallint not null  references dims.dim_pollutant_src(src_no),
    mean_val         float8,
    min_val          float8,
    max_val          float8
);
create index if not exists fact_tier1_batch_no_idx on public.fact_guidebook(batch_no);


------------------------------------------------------------
-- Fact Tier 2
------------------------------------------------------------
create table if not exists public.fact_tier2(
    tier2_no             serial             primary key,
    batch_no             int      not null,
    fuel_no              int      not null  references dims.dim_fuel(fuel_no),
    category_no          smallint not null  references dims.dim_category(category_no),
    tech_no              smallint not null  references dims.dim_technology(tech_no),
    cat_size_no          smallint not null  references dims.dim_cat_size(cat_size_no),
    co                   float8   check (co >= 0),
    nmvoc                float8   check (nmvoc >= 0),
    nox                  float8   check (nox >= 0),
    n2o                  float8   check (n2o >= 0),
    nh3                  float8   check (nh3 >= 0),
    pb                   float8   check (pb >= 0),
    co2                  float8   check (co2 >= 0),
    co2_lube             float8   check (co2_lube >= 0),
    pm2_5                float8   check (pm2_5 >= 0),
    o_phenylenepyrene    float8   check (o_phenylenepyrene >= 0),
    benzo_k_fluoranthene float8   check (benzo_k_fluoranthene >= 0),
    benzo_b_fluoranthene float8   check (benzo_b_fluoranthene >= 0),
    benzo_a_pyrene       float8   check (benzo_a_pyrene >= 0)
);
create index if not exists fact_tier2_batch_no_idx on public.fact_guidebook(batch_no);


/**************************************************************************************************************************
*
* Fact Views
*
***************************************************************************************************************************/
------------------------------------------------------------
-- Fact Tier 1 mean value view
------------------------------------------------------------
create or replace view public.fact_tier1_mean as
select batch_no,
       category_no,
       fuel_no,
       max(mean_val) filter ( where pollutant_name = 'CO' ) as co,
       max(mean_val) filter ( where pollutant_name = 'NMVOC' ) as nmvoc,
       max(mean_val) filter ( where pollutant_name = 'NOx' ) as nox,
       max(mean_val) filter ( where pollutant_name = 'N2O' ) as n2o,
       max(mean_val) filter ( where pollutant_name = 'NH3' ) as nh3,
       max(mean_val) filter ( where pollutant_name = 'Pb' ) as pb,
       max(mean_val) filter ( where pollutant_name = 'CO2' and src_name = 'lubricant oil' ) as co2_lube,
       max(mean_val) filter ( where pollutant_name = 'CO2' and src_name = 'fuel' ) as co2,
       max(mean_val) filter ( where pollutant_name = 'TSP') as pm2_5,
       max(mean_val) filter ( where pollutant_name = 'Indeno(1,2,3-cd)pyrene') as o_phenylenepyrene,
       max(mean_val) filter ( where pollutant_name = 'Benzo(k)fluoranthene') as benzo_k_fluoranthene,
       max(mean_val) filter ( where pollutant_name = 'Benzo(b)fluoranthene') as benzo_b_fluoranthene,
       max(mean_val) filter ( where pollutant_name = 'Benzo(a)pyrene') as benzo_a_pyrene
from public.fact_tier1
    inner join dims.dim_pollutant using (pollutant_no)
    inner join dims.dim_pollutant_src on src_no = pollutant_src_no
group by batch_no, category_no, fuel_no;

------------------------------------------------------------
-- Fact Tier 1 min value view
------------------------------------------------------------
create or replace view public.fact_tier1_min as
select batch_no,
       category_no,
       fuel_no,
       max(min_val) filter ( where pollutant_name = 'CO' ) as co,
       max(min_val) filter ( where pollutant_name = 'NMVOC' ) as nmvoc,
       max(min_val) filter ( where pollutant_name = 'NOx' ) as nox,
       max(min_val) filter ( where pollutant_name = 'N2O' ) as n2o,
       max(min_val) filter ( where pollutant_name = 'NH3' ) as nh3,
       max(min_val) filter ( where pollutant_name = 'Pb' ) as pb,
       max(min_val) filter ( where pollutant_name = 'CO2' and src_name = 'lubricant oil' ) as co2_lube,
       max(min_val) filter ( where pollutant_name = 'CO2' and src_name = 'fuel' ) as co2,
       max(min_val) filter ( where pollutant_name = 'TSP') as pm2_5,
       max(min_val) filter ( where pollutant_name = 'Indeno(1,2,3-cd)pyrene') as o_phenylenepyrene,
       max(min_val) filter ( where pollutant_name = 'Benzo(k)fluoranthene') as benzo_k_fluoranthene,
       max(min_val) filter ( where pollutant_name = 'Benzo(b)fluoranthene') as benzo_b_fluoranthene,
       max(min_val) filter ( where pollutant_name = 'Benzo(a)pyrene') as benzo_a_pyrene
from public.fact_tier1
    inner join dims.dim_pollutant using (pollutant_no)
    inner join dims.dim_pollutant_src on src_no = pollutant_src_no
group by batch_no, category_no, fuel_no;

------------------------------------------------------------
-- Fact Tier 1 max value view
------------------------------------------------------------
create or replace view public.fact_tier1_max as
select batch_no,
       category_no,
       fuel_no,
       max(max_val) filter ( where pollutant_name = 'CO' ) as co,
       max(max_val) filter ( where pollutant_name = 'NMVOC' ) as nmvoc,
       max(max_val) filter ( where pollutant_name = 'NOx' ) as nox,
       max(max_val) filter ( where pollutant_name = 'N2O' ) as n2o,
       max(max_val) filter ( where pollutant_name = 'NH3' ) as nh3,
       max(max_val) filter ( where pollutant_name = 'Pb' ) as pb,
       max(max_val) filter ( where pollutant_name = 'CO2' and src_name = 'lubricant oil' ) as co2_lube,
       max(max_val) filter ( where pollutant_name = 'CO2' and src_name = 'fuel' ) as co2,
       max(max_val) filter ( where pollutant_name = 'TSP') as pm2_5,
       max(max_val) filter ( where pollutant_name = 'Indeno(1,2,3-cd)pyrene') as o_phenylenepyrene,
       max(max_val) filter ( where pollutant_name = 'Benzo(k)fluoranthene') as benzo_k_fluoranthene,
       max(max_val) filter ( where pollutant_name = 'Benzo(b)fluoranthene') as benzo_b_fluoranthene,
       max(max_val) filter ( where pollutant_name = 'Benzo(a)pyrene') as benzo_a_pyrene
from public.fact_tier1
    inner join dims.dim_pollutant using (pollutant_no)
    inner join dims.dim_pollutant_src on src_no = pollutant_src_no
group by batch_no, category_no, fuel_no;


