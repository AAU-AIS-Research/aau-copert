create or replace function public.get_closest_vertex(point geometry, p_road_map_no smallint) returns int as $$
    with road_map as (
       select road_geom_no
       from public.fact_road
       where road_map_no = p_road_map_no
    ), clossest_segment as (
    select road_geom_no,
           point as location,
           geom
    from road_map
       inner join dims.dim_road_geom using (road_geom_no)
    order by point <-> geom
    limit 1
    ), map_segment as (
        select location,
               geom,
               source,
               target
        from clossest_segment
            inner join fact_road using (road_geom_no)
    ), candidates as (
        select source                               as node,
               location <-> st_startpoint(geom) as dist
        from map_segment
        union
        select target                               as node,
               location <-> st_endpoint(geom)   as dist
        from map_segment
    )
    select node
    from candidates
    order by dist
    limit 1;
$$ language sql stable;
