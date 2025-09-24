with profile as (
    select profile_meta_no
    from tier2.profile_meta
    where profile_id = %s
), segment as (
    select *
    from tier2.map_emission
    where road_id = %s
)
select fuel_name,
       abb as veh_cat,
       size_name as size,
       tech_name as eruo_norm,
       co,
       nmvoc,
       nox,
       pm2_5,
       n2o,
       nh3,
       pb,
       co2,
       co2_lube,
       co2_eq,
       o_phenylenepyrene,
       benzo_k_fluoranthene,
       benzo_b_fluoranthene,
       benzo_a_pyrene
from segment
    inner join profile using(profile_meta_no)
    inner join dims.dim_fuel using(fuel_no)
    inner join dims.dim_category using(category_no)
    inner join dims.dim_cat_size using (cat_size_no)
    inner join dims.dim_technology using (tech_no);
    