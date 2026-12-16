# RouteWise — Smart Delivery Route Optimizer

A courier can take the shortest road between every pair of deliveries and still waste kilometres by visiting them in the wrong order. RouteWise lets you separate those decisions on the supplied Thapar campus diagram or a fictional demo network. Enter a trip, compare orders, close roads, replay search steps and save the outcome locally.

## Run on this Windows workspace

Use PowerShell. The local environment can read the existing system Python packages. No package installation is needed here.

```powershell
Set-Location D:\RouteWise
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [the planner](http://127.0.0.1:8000/) or [Swagger](http://127.0.0.1:8000/docs). The same process serves the UI and API. Stop with Ctrl+C. For a separate static development server, run `npm.cmd --prefix frontend run dev` in another terminal with Python on PATH and visit http://127.0.0.1:5173. Port 5173 calls the API on 8000.

## Environment on another computer

Use Python 3.13 and the exact direct dependencies in [requirements-dev](backend/requirements-dev.txt) and [requirements](backend/requirements.txt). Node 24 is only needed for build and utility tests. The following setup is for a fresh machine where dependency installation is permitted.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app
```

Linux or macOS from the repository root

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements-dev.txt
.venv/bin/python -m uvicorn backend.main:app
```

The UI uses native JavaScript modules, CSS, SVG and Fetch to work with no additional packages. There is no npm install step. Tested locally with Python 3.13.2, Node 24.15.0 and npm 11.12.1. FastAPI validates requests through Pydantic. SQLAlchemy Core stores history in SQLite. Set environment variables in the shell using [.env.example](.env.example) as a reference. Files named .env are not loaded automatically.

## Thapar Campus

The planner opens on Thapar. Click Main Entrance and the Main Auditorium building, then calculate. The direct route is approximately 300 m by calibration. Close the road between the parking turn and auditorium turn and recalculate for a roughly 373 m alternative.

For an ordering exercise enter Main Entrance → Hostel D → Library → Sports Complex → TSLAS Gate. On this drawing the baseline is about 4.11 km and the best tested order is about 2.60 km. These are diagram estimates. Road access and real travel distances have not been surveyed. Switch networks using the header menu. Save first, because switching resets the form.

## Willow Campus demo

Select **Demo / custom map** in the header for the fictional network used by the benchmarks and exercises.

1. Click Main Gate, South Gate, Central Library, Hostel A and Cafeteria in that order. Search and dropdowns work too. Use the arrows to reorder or × to remove.
2. Compare Dijkstra and A* with Original order. Then select Nearest Neighbour + 2-opt and calculate. This trip went from 5,683.5 m to 3,049.0 m. Change speed to see the time estimate change. Try returning to the start.
3. Enable Close roads, click a blue segment, then calculate again. Reopen it and calculate. Save, open Route History, reload or export a CSV.
4. In Algorithm Comparison try Main Gate to Central Library. Compare the three charts. In Algorithm Visualizer choose South Gate and step through the frontier.

```mermaid
flowchart LR
  UI[Browser and SVG] <-->|JSON| API[FastAPI]
  API --> Engine[Search and ordering]
  Engine --> Graph[In-memory adjacency list]
  JSON[Local road data] --> Graph
  API --> DB[(SQLite history)]
```

[API reference](docs/API.md) covers graph and location queries, shortest paths, optimization, comparison, visualization and history. The [datasets](backend/data/DATASET.md) include Thapar with 103 vertices and 123 roads and Willow with 120 vertices and 179 roads. No tile or routing service is required. The optional OSMnx preprocessing script has not been run against live data.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m backend.scripts.benchmark
```

On Linux replace the Python executable with .venv/bin/python and npm.cmd with npm. The build checks module syntax and copies the static app into frontend/dist. To repeat the browser test, set `$env:ROUTEWISE_DB=".smoke.db"` in a separate terminal before starting Uvicorn on port 8017. Open /smoke.html there and run once. It saves a test route and inspects the CSV blob without writing to Downloads. Use a disposable database only.

In the [measured runs](docs/BENCHMARKS.md), average distance savings were 42.55% across five ten-stop arrangements. A* settled 144.0 nodes on average versus 413.9 for Dijkstra on one synthetic 1,000-node graph. These are sample results. See [raw records](benchmarks/results).

## Study path

Start with [architecture](docs/ARCHITECTURE.md), [code walkthrough](docs/CODE_WALKTHROUGH.md) and [algorithms](docs/ALGORITHMS.md). Use the [seven-day guide](docs/LEARNING_GUIDE.md) and [interview questions](docs/INTERVIEW_PREPARATION.md) for practice. See [limits](docs/LIMITATIONS.md) before describing results. Future work could add service windows, dynamic travel costs and multi-vehicle assignment.
