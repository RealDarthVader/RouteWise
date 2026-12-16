from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    start: str
    blocked_edges: list[str] = Field(default_factory=list)


class Pair(Settings):
    destination: str


class Search(Pair):
    algorithm: Literal["dijkstra", "astar", "bfs"] = "dijkstra"


class Plan(Settings):
    stops: list[str] = Field(min_length=1, max_length=10)
    algorithm: Literal["dijkstra", "astar"] = "dijkstra"
    optimization: Literal["original", "nearest_neighbor", "nearest_neighbor_2opt"] = (
        "nearest_neighbor_2opt"
    )
    return_to_start: bool = False
    average_speed_kmph: float = Field(default=20, ge=1, le=150)

    @model_validator(mode="after")
    def distinct(self):
        if len(set([self.start, *self.stops])) != len(self.stops) + 1:
            raise ValueError("Stops must be unique and different from the start")
        return self


class PathResult(BaseModel):
    reachable: bool
    path: list[str]
    edge_ids: list[str]
    hops: int | None
    distance_m: float | None
    nodes_visited: int
    visited_order: list[str]
    events: list[dict] | None
    execution_time_ms: float


class Candidate(BaseModel):
    order: list[str]
    path: list[str]
    edge_ids: list[str]
    distance_m: float | None
    segments: list[dict]
    error: str | None


class Summary(BaseModel):
    original: Candidate
    greedy: Candidate
    improved: Candidate
    final: Candidate
    algorithm: str
    optimization: str
    stop_count: int
    two_opt: dict
    distance_saved_m: float | None
    percentage_saved: float | None
    estimated_minutes: float | None
    runtime_ms: float
