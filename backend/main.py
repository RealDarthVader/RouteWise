from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend import history
from backend.dataset import load
from backend.optimize import optimize
from backend.schemas import Pair, PathResult, Plan, Search, Summary
from backend.search import SEARCH


@asynccontextmanager
async def lifespan(app):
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


@app.get("/api/graph")
def network():
    return data


@app.get("/api/locations")
@app.get("/api/locations/search")
def locations(q: str = ""):
    return [n for n in graph.nodes.values() if q.casefold() in n.name.casefold()]


@app.get("/api/locations/nearest")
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


@app.post("/api/routes/shortest")
def shortest(request: Search) -> PathResult:
    return run(request)


@app.post("/api/routes/visualize")
def visualize(request: Search) -> PathResult:
    return run(request, True)


@app.post("/api/routes/compare")
def compare(request: Pair) -> dict[str, PathResult]:
    validate(request)
    return {
        key: fn(graph, request.start, request.destination, set(request.blocked_edges))
        for key, fn in SEARCH.items()
    }


@app.post("/api/routes/optimize")
def plan(request: Plan) -> Summary:
    validate(request)
    return optimize(graph, **request.model_dump())


app.include_router(history.router(data["id"], plan))
app.mount(
    "/",
    StaticFiles(directory=Path(__file__).parents[1] / "frontend", html=True),
    name="web",
)
