# Architecture

A graph links vertices (locations) by edges (roads). RoadGraph.nodes and edges index records by ID. Use len for counts, in for membership and .get for optional lookups. Each adjacency list holds outgoing (neighbour, road) pairs. Reading the list costs expected O(1), scanning it O(degree). Parallel roads retain distinct IDs. weight returns the minimum length, while searches record the actual edge taken. Sparse roads use O(V + E) space compared with O(V²) cells for a matrix, which offers constant-time pair lookup.
