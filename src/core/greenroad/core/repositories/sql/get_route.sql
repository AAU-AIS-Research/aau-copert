create temporary view graph as
    with envelope as (
        select st_buffer(st_makeenvelope(
            :xmin,
            :ymin,
            :xmax,
            :ymax,
            4326
        )::geography, :buffer_size) as geom
    )
    select road_no         as id,
           source,
           target,
           cost,
           reverse_cost
    from envelope
        inner join dims.dim_road_geom as rg on
        (
            st_intersects(rg.geom, envelope.geom::geometry)
        )
        left join public.fact_road using (road_geom_no)
    where road_map_no = :road_map_no;


with nodes as (
    select public.get_closest_vertex(st_point(:x1, :y1, 4326), cast(:road_map_no as smallint)) as source,
           public.get_closest_vertex(st_point(:x2, :y2, 4326), cast(:road_map_no as smallint)) as target
), route as (
    {routing}
), route_geom as (
    select st_linemerge(st_union(geom))     as geom,
           sum(length)                      as length
    from route
    inner join public.fact_road             as map  on route.edge = map.road_no
    inner join dims.dim_road_geom           as road on map.road_geom_no = road.road_geom_no
), profile as(
    {profile}
), emissions as (
    {emissions}
), emission_route as (
    select * from route_geom, emissions
)
select jsonb_build_object(
    'type',       'Feature',
    'id', CONCAT_WS(
        ',',
        public.get_closest_vertex(st_point(:x1, :y1, 4326), cast(:road_map_no as smallint)),
        public.get_closest_vertex(st_point(:x2, :y2, 4326), cast(:road_map_no as smallint))
    ),
    'geometry',   st_asgeojson(geom)::jsonb,
    'properties', to_jsonb(emission_route) - 'geom'
) as feature
from emission_route;