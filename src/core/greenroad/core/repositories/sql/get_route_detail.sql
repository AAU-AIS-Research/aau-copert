create temporary view graph as
    with envelope as (
        select st_buffer(ST_Envelope(st_union(geom))::geography, :buffer_size) as geom
        from fact_road
            inner join dims.dim_road_geom using (road_geom_no)
        where source in (:source, :target)
           or target in (:source, :target)
    )
    select road_no     as id,
           source,
           target,
           cost,
           reverse_cost
    from envelope
        inner join dims.dim_road_geom as rg on
        (
            st_intersects(rg.geom, envelope.geom::geometry)
        )
        inner join public.fact_road using (road_geom_no)
    where road_map_no = :road_map_no;


with nodes as (
    select :source as source,
           :target as target
), route as (
    {routing}
), profile as(
    {profile}
)
{emissions}
