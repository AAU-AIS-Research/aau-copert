select route.* 
from nodes, pgr_dijkstra(
    'select * from graph;',
    nodes.source,
    nodes.target
) as route
order by seq