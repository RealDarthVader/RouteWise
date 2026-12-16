# RouteWise — Smart Delivery Route Optimizer

**[Open the live planner](https://route-wise-teal.vercel.app/)** · [API documentation](https://route-wise-teal.vercel.app/docs) · [Benchmarks](docs/BENCHMARKS.md)

RouteWise plans a delivery run for one driver with up to ten stops. It finds the shortest path between stops, compares delivery orders, and shows the distance saved on an interactive map. The default network covers Thapar Institute of Engineering and Technology in Patiala.

The planner runs locally and works offline after setup. It uses custom Python algorithms and bundled road data, so it needs no map API key or external routing service.

## Architecture

```mermaid
flowchart LR
    UI["Browser · JavaScript and SVG"] <-->|HTTP and JSON| API["FastAPI + Pydantic"]
    API --> Search["Shortest-path search"]
    API --> Planner["Delivery ordering"]
    Planner -->|Pairwise routes| Search
    Search --> Graph["In-memory adjacency list"]
    Data["Campus road data · JSON"] -->|Load at startup| Graph
    UI <-->|Live demo| Browser[(Browser storage)]
    API <-->|SQLAlchemy| DB[("SQLite or optional PostgreSQL")]
```

The browser handles map interaction and displays results. FastAPI serves the frontend, validates requests and runs the routing algorithms. SQLite stores local trips. The live demo stores trips in your browser, with no database account required. Route planning and CSV export work independently of the database.

When you select **Optimize route**, the backend takes three steps.

1. **Build a distance matrix.** Run Dijkstra or A* between each ordered pair of selected locations. Cache the distance and road IDs for each leg. Keeping directions separate supports one-way roads.
2. **Compare delivery orders.** Score the entered order, build a route with Nearest Neighbour, then try reversing sections with 2-opt. Include the return leg in every score when requested.
3. **Draw the best route found.** Pick the shortest feasible candidate among the enabled methods and join its road segments. Keeping the original order as a candidate ensures a feasible trip never gets longer.

Road closures apply only to the current request. The search skips blocked road IDs, so other sessions can use the same graph.

[Architecture details](docs/ARCHITECTURE.md) · [Request walkthrough](docs/CODE_WALKTHROUGH.md) · [Algorithm guide](docs/ALGORITHMS.md)

## Live screenshots

These views come from the [live Thapar Campus planner](https://route-wise-teal.vercel.app/). Select a screenshot to open it at full size.

| Route planner | Algorithm comparison | Algorithm visualizer |
|:---:|:---:|:---:|
| [![Four campus deliveries reordered to save 36.8% of the original distance](docs/screenshots/planner.jpg)](docs/screenshots/planner.jpg) | [![Main Entrance to Library results for BFS, A* and Dijkstra with distance and search charts](docs/screenshots/comparison.jpg)](docs/screenshots/comparison.jpg) | [![Dijkstra paused at B Block on step 21 of 27 with eight nodes in the frontier](docs/screenshots/visualizer.jpg)](docs/screenshots/visualizer.jpg) |

On the trip from **Main Entrance to Library**, BFS finds an eight-hop route covering 833.1 m. A* and Dijkstra both take eleven hops but cover only 640 m. The visualizer shows how Dijkstra explores the campus along the way.

## Example delivery run

Start at **Main Entrance** on Thapar Campus. Add Hostel D, Library, Sports Complex and TSLAS Gate in that order. Choose **A\*** and **Nearest Neighbour + 2-opt**, with **Return to start** turned off.

| Method | Delivery order after Main Entrance | Estimated distance |
|---|---|---:|
| Entered order | Hostel D → Library → Sports Complex → TSLAS Gate | 4.11 km |
| Nearest Neighbour | Library → TSLAS Gate → Sports Complex → Hostel D | 3.00 km |
| Nearest Neighbour + 2-opt | TSLAS Gate → Library → Sports Complex → Hostel D | **2.60 km** |

Reordering the four deliveries saves **1.51 km (36.8%)** on this map. The final improvement comes from swapping the first two stops in the greedy route.

> Thapar distances are estimates. The graph was traced from a campus diagram and scaled using an approximate 300 m distance from Main Entrance to Main Auditorium. Actual road lengths and access restrictions may differ.

## Features

| View | What you can do |
|---|---|
| **Route Planner** | Search or click locations, reorder stops, set an average speed, close roads and compare the original and selected routes. |
| **Algorithm Comparison** | Compare BFS, Dijkstra and A* on the same trip by distance, hops, nodes visited and runtime. Compare delivery orders separately. |
| **Algorithm Visualizer** | Play, pause or step through a search. Watch the frontier, visited nodes and final path change with each step. |
| **Route History** | Save a trip, reopen it on the matching network, recalculate it or export its legs as CSV. |

To try a detour, route from **Main Entrance** to **Main Auditorium**. Select **Close roads**, click the segment between the parking and auditorium turns, then recalculate. The estimated distance increases from 300 m to about 373 m.

## Algorithms

| Algorithm | Role in RouteWise |
|---|---|
| Breadth-first search | Finds the fewest road segments. A route with fewer segments can cover more metres. |
| Dijkstra | Finds a minimum-distance path using a binary min-heap and non-negative road lengths. |
| A* | Uses a straight-line lower bound to guide weighted search. Falls back to a zero estimate when the graph cannot guarantee that bound. |
| Nearest Neighbour | Visits the closest remaining destination using road distances from the matrix. |
| 2-opt | Reverses sections of the delivery order and keeps changes that reduce the full trip distance. |

Dijkstra and A* find shortest paths for individual legs. The ordering heuristics can miss the best overall sequence. Tests and benchmarks enumerate permutations for up to seven stops to measure that gap.

## Getting started

Use **Python 3.13**. One Uvicorn process serves both the application and API. Node.js is only needed for frontend tests and the optional static build.

```sh
git clone https://github.com/RealDarthVader/RouteWise.git
cd RouteWise
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

### Linux and macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m uvicorn backend.main:app --reload
```

Open the [route planner](http://127.0.0.1:8000/) or [interactive API documentation](http://127.0.0.1:8000/docs). SQLite creates `routewise.db` on first startup. Stop the server with Ctrl+C.

## Hosting on Vercel

The [deployment guide](docs/DEPLOYMENT.md) covers GitHub integration and Neon PostgreSQL. The hosted app renders an SVG schematic from the campus graph. The original campus artwork and local SQLite files are excluded from deployment.

## Road networks

| Network | Locations | Road segments | Purpose |
|---|---:|---:|---|
| Thapar Campus | 103 | 123 | Default campus map with 59 named access points |
| Willow Campus | 120 | 179 | Reproducible fictional network for experiments and benchmarks |

Select **Demo / custom map** in the header to switch to Willow. Try Main Gate to Central Library to see why BFS chooses a longer one-hop road while Dijkstra and A* choose two shorter roads.

Set `ROUTEWISE_GRAPH` to use a different JSON network in the demo slot or `ROUTEWISE_DB` to change the SQLite file. Set these variables in your shell before startup. See the [dataset guide](backend/data/DATASET.md) for map attribution, calibration and optional OpenStreetMap preprocessing.

## API example

Send a `POST` request to `/thapar/api/routes/optimize` to reproduce the four-stop example.

```json
{
  "start": "main_gate",
  "stops": ["hostel_d", "library", "sports_complex", "tslas_gate"],
  "algorithm": "astar",
  "optimization": "nearest_neighbor_2opt",
  "return_to_start": false
}
```

The response includes the original, greedy, improved and selected routes, plus distance saved, estimated moving time and runtime. Use `/api` for Willow or a custom network. See the [API reference](docs/API.md) for location search, road closures, visualization and history.

## Benchmarks

The [benchmark suite](backend/scripts/benchmark.py) runs 750 searches across five synthetic graph sizes, from 50 to 1,000 nodes. Each algorithm uses the same ten endpoint pairs per size, with five runs per pair.

| Search on the 1,000-node graph | Median time | Mean nodes visited |
|---|---:|---:|
| BFS | 0.3732 ms | 408.5 |
| Dijkstra | 0.7433 ms | 413.9 |
| A* | 0.1899 ms | 144.0 |

On Willow Campus, the selected route averaged **42.55% less distance** than the entered order across five ten-stop trips. Across five seven-stop trips, the selected route averaged **0.68% above the exact optimum**. These results describe the sampled trips and test machine.

[Methodology and full results](docs/BENCHMARKS.md) · [Raw CSV and JSON data](benchmarks/results/)

## Development and testing

Activate the virtual environment with `.\.venv\Scripts\Activate.ps1` on Windows or `source .venv/bin/activate` on Linux and macOS. Run the following commands from the repository root.

```sh
python -m pip install -r backend/requirements-dev.txt
python -m pytest -q
python -m ruff check backend
python -m ruff format --check backend
```

For frontend checks, use Node.js 24. The browser modules have no npm dependencies.

```sh
npm --prefix frontend test
npm --prefix frontend run build
```

Run `python -m backend.scripts.benchmark` to regenerate the benchmark report and raw result files. For the [browser smoke test](frontend/smoke.html), start the server with a disposable `ROUTEWISE_DB` and visit `/smoke.html`. The test saves a sample trip.

## Repository guide

| Path | Contents |
|---|---|
| [backend/](backend/) | FastAPI endpoints, graph representation, search, delivery ordering and SQLite persistence |
| [backend/data/](backend/data/) | Campus networks and dataset notes |
| [backend/scripts/](backend/scripts/) | Graph generation, optional OSM import and benchmarks |
| [backend/tests/](backend/tests/) | Algorithm, API and database tests, including independent NetworkX checks |
| [frontend/src/](frontend/src/) | JavaScript modules, CSS, interactive SVG map and campus artwork |
| [docs/](docs/) | Architecture, algorithms, API reference, request walkthrough, benchmarks and limitations |

## Scope and limitations

RouteWise models one vehicle and up to ten distinct deliveries. Moving time assumes constant speed and excludes traffic, parking and unloading. Local SQLite history is shared by anyone using the same server. The live demo stores up to 50 trips per map in the current browser profile. Clearing site data deletes them. The campus map is intended for routing experiments. See [limitations](docs/LIMITATIONS.md) for details on graph coverage, access and scaling.
