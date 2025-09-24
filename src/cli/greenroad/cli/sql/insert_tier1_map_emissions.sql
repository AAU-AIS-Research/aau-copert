set constraints all deferred;
set local work_mem to '1GB';

with road_class as (
    select class_no
    from dims.dim_road_class
    where class_name = %s
), map as (
    select road_map_no
    from dims.dim_road_map
    where map_name = %s
), roads as (
    select road_no,
           road_map_no,
           length
    from public.fact_road
        inner join road_class using (class_no)
        inner join map using (road_map_no)
), selected_profile as (
    select profile_meta_no
    from tier1.profile_meta
    where profile_id = %s
), load as (
    select road_no,
           road_map_no,
           profile_meta_no,
           fuel_no,
           category_no,
           {seg_cls_col} * length as seg_load
    from tier1.profile
        inner join selected_profile using (profile_meta_no)
        cross join roads
    where {seg_cls_col} > 0
)
insert into tier1.map_emission (
    road_no,
    road_map_no,
    profile_meta_no,
    category_no,
    fuel_no,
    co,
    nmvoc,
    nox,
    n2o,
    nh3,
    pb,
    co2_lube,
    co2,
    co2_eq,
    pm2_5,
    o_phenylenepyrene,
    benzo_k_fluoranthene,
    benzo_b_fluoranthene,
    benzo_a_pyrene
)
select road_no,
       road_map_no,
       profile_meta_no,
       category_no,
       fuel_no,
       seg_load * co                           as co,
       seg_load * nmvoc                        as nmvoc,
       seg_load * nox                          as nox,
       seg_load * n2o                          as n2o,
       seg_load * nh3                          as nh3,
       seg_load * pb                           as pb,
       seg_load * co2_lube                     as co2_lube,
       seg_load * co2                          as co2,
       seg_load * (
           coalesce(co2_lube, 0)
           + coalesce(co2, 0) 
           + coalesce(n2o, 0) * 298
       ) as co2_eq,
       seg_load * pm2_5                        as pm2_5,
       seg_load * o_phenylenepyrene            as o_phenylenepyrene,
       seg_load * benzo_k_fluoranthene         as benzo_k_fluoranthene,
       seg_load * benzo_b_fluoranthene         as benzo_b_fluoranthene,
       seg_load * benzo_a_pyrene               as benzo_a_pyrene
from load
    inner join public.fact_tier1_mean using (fuel_no, category_no)
where road_no between %s and %s;