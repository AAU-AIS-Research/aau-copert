with profile as (
    select profile_meta_no
    from tier1.profile_meta
    where profile_id = %s
)
select fuel_name,
       abb as veh_cat,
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
from tier1.road_emission
    inner join profile using(profile_meta_no)
    inner join dims.dim_fuel using(fuel_no)
    inner join dims.dim_category using(category_no)
where road_id = %s and road_map_no = %s;
