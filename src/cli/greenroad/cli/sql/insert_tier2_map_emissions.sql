set constraints all deferred;
set local work_mem to '1GB';

with seg_class as (
    select class_no
    from dims.dim_segment_class
    where class_name = %s
), segments as (
    select seg_id, length
    from public.fact_map
        inner join seg_class using (class_no)
), selected_profile as (
    select profile_meta_no
    from tier2.profile_meta
    where profile_id = %s
), load as (
    select seg_id,
           profile_meta_no,
           fuel_no,
           category_no,
           tech_no,
           cat_size_no,
           {seg_cls_col} * length as seg_load
    from tier2.profile
        inner join selected_profile using (profile_meta_no)
        cross join segments
    where {seg_cls_col} > 0
)
insert into tier2.map_emission (
    seg_id,
    batch_no,
    profile_meta_no,
    category_no,
    fuel_no,
    cat_size_no,
    tech_no,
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
select seg_id,
       %s                              as batch_no,
       profile_meta_no,
       category_no,
       fuel_no,
       cat_size_no,
       tech_no,
       seg_load * co                   as co,
       seg_load * nmvoc                as nmvoc,
       seg_load * nox                  as nox,
       seg_load * n2o                  as n2o,
       seg_load * nh3                  as nh3,
       seg_load * pb                   as pb,
       seg_load * co2_lube             as co2_lube,
       seg_load * co2                  as co2,
       seg_load * (
           coalesce(co2_lube, 0)
           + coalesce(co2, 0) 
           + coalesce(n2o, 0) * 298
       ) as co2_eq,
       seg_load * pm2_5                as pm2_5,
       seg_load * o_phenylenepyrene    as o_phenylenepyrene,
       seg_load * benzo_k_fluoranthene as benzo_k_fluoranthene,
       seg_load * benzo_b_fluoranthene as benzo_b_fluoranthene,
       seg_load * benzo_a_pyrene       as benzo_a_pyrene
from load
    inner join public.fact_tier2 using (fuel_no, category_no, tech_no, cat_size_no)
where seg_id between %s and %s;