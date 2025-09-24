with road_geom as (
    select road_geom_no,
           road_name,
           geom
    from dims.dim_road_geom
    order by geom <-> st_point(%s, %s, 4326)
    limit 1
), tbl_filter as (
    select road_no,
           road_name,
           length,
           geom
    from public.fact_road
        inner join road_geom using(road_geom_no)
    where road_map_no = %s
), profile as (
    select profile_meta_no
    from tier2.profile_meta
    where profile_id = %s
), aggregation as (
select road_id,
       road_name,
       length,
       geom,
       sum(co)                      as co,
       sum(nmvoc)                   as nmvoc,
       sum(nox)                     as nox,
       sum(pm2_5)                   as pm2_5,
       sum(n2o)                     as n2o,
       sum(nh3)                     as nh3,
       sum(pb)                      as pb,
       sum(co2)                     as co2,
       sum(co2_lube)                as co2_lube,
       sum(co2_eq)                  as co2_eq,
       sum(o_phenylenepyrene)       as o_phenylenepyrene,
       sum(benzo_k_fluoranthene)    as benzo_k_fluoranthene,
       sum(benzo_b_fluoranthene)    as benzo_b_fluoranthene,
       sum(benzo_a_pyrene)          as benzo_a_pyrene
from tier2.road_emission
    inner join tbl_filter using(road_no)
    inner join profile    using(profile_meta_no)
group by road_id, road_name, length, geom
)
select jsonb_build_object(
    'type',       'Feature',
    'id',         road_id,
    'geometry',   st_asgeojson(geom)::jsonb,
    'properties', to_jsonb(aggregation) - 'road_id' - 'geom'
) as geojson
from aggregation;
