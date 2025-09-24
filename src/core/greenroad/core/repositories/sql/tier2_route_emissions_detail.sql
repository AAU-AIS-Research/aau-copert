select fuel_name,
       abb                           as veh_cat,
       size_name                     as size,
       tech_name                     as euro_norm,
       sum(co)                       as co,
       sum(nmvoc)                    as nmvoc,
       sum(nox)                      as nox,
       sum(pm2_5)                    as pm2_5,
       sum(n2o)                      as n2o,
       sum(nh3)                      as nh3,
       sum(pb)                       as pb,
       sum(co2)                      as co2,
       sum(co2_lube)                 as co2_lube,
       sum(o_phenylenepyrene)        as o_phenylenepyrene,
       sum(benzo_k_fluoranthene)     as benzo_k_fluoranthene,
       sum(benzo_b_fluoranthene)     as benzo_b_fluoranthene,
       sum(benzo_a_pyrene)           as benzo_a_pyrene
from route
    inner join public.fact_road      as map      on route.edge = map.road_no
    inner join tier2.map_emission    as emission on route.edge = emission.road_no
    inner join profile             using (profile_meta_no)
    inner join dims.dim_fuel       using (fuel_no)
    inner join dims.dim_category   using (category_no)
    inner join dims.dim_cat_size   using (cat_size_no)
    inner join dims.dim_technology using (tech_no)
group by fuel_name, abb, size_name, tech_name