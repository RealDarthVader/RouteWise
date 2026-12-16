import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend import history
from backend.dataset import DATA, load
from backend.optimize import optimize
from backend.schemas import Pair, PathResult, Plan, Search, Summary
from backend.search import SEARCH


@asynccontextmanager
async def lifespan(app):
    if not history.hosted:
        history.metadata.create_all(history.engine)
    yield


graph, data = load()
app = FastAPI(title="RouteWise", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    err = exc.errors()[0]
    return JSONResponse(
        {"detail": " ".join(map(str, err["loc"][1:])) + " — " + err["msg"]}, 422
    )


@app.get("/api/health")
def health():
    return {"status": "ok", "application": "RouteWise"}


def network_api(graph, data):
    """Bind each request to one network without changing global session state."""
    api = APIRouter()

    @api.get("/api/graph")
    def network():
        if history.hosted:
            return {
                **data,
                "hosted": True,
                "browser_history": not bool(os.getenv("DATABASE_URL")),
            }
        return data

    @api.get("/api/locations")
    @api.get("/api/locations/search")
    def locations(q: str = ""):
        return [n for n in graph.nodes.values() if q.casefold() in n.name.casefold()]

    @api.get("/api/locations/nearest")
    def nearest(
        x: float = Query(allow_inf_nan=False), y: float = Query(allow_inf_nan=False)
    ):
        return graph.nearest(x, y)

    def validate(request):
        others = request.stops if isinstance(request, Plan) else [request.destination]
        for node in [request.start, *others]:
            if node not in graph.nodes:
                raise HTTPException(422, f"Unknown location {node}")
        if set(request.blocked_edges).difference(graph.edges):
            raise HTTPException(422, "Unknown blocked road")

    def run(request, trace=False):
        validate(request)
        if trace and len(graph.nodes) > 500:
            raise HTTPException(422, "Use a network of up to 500 nodes for playback")
        return SEARCH[request.algorithm](
            graph, request.start, request.destination, set(request.blocked_edges), trace
        )

    @api.post("/api/routes/shortest")
    def shortest(request: Search) -> PathResult:
        return run(request)

    @api.post("/api/routes/visualize")
    def visualize(request: Search) -> PathResult:
        return run(request, True)

    @api.post("/api/routes/compare")
    def compare(request: Pair) -> dict[str, PathResult]:
        validate(request)
        return {
            key: fn(
                graph, request.start, request.destination, set(request.blocked_edges)
            )
            for key, fn in SEARCH.items()
        }

    @api.post("/api/routes/optimize")
    def plan(request: Plan) -> Summary:
        validate(request)
        return optimize(graph, **request.model_dump())

    api.include_router(history.router(data["id"], plan))

    return api


app.include_router(network_api(graph, data))
app.include_router(
    network_api(*load(DATA / "thapar.json")), prefix="/thapar", tags=["Thapar Campus"]
)
web = Path(__file__).parents[1] / "frontend"
if history.hosted:
    # Only ship the app assets. Local smoke tests and the original diagram stay offline.
    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(web / "index.html")

    @app.get("/src/{filename}", include_in_schema=False)
    def asset(filename: str):
        if filename not in {
            "main.js",
            "ui.js",
            "lab.js",
            "map.js",
            "planner.js",
            "style.css",
        }:
            raise HTTPException(404)
        return FileResponse(web / "src" / filename)
else:
    app.mount("/", StaticFiles(directory=web, html=True), name="web")
