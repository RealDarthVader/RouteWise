"""Persist both request and computed result so reopening preserves measured values."""

import csv
import io
import os
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import (
    JSON,
    Column,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    select,
)

from backend.schemas import Plan

metadata = MetaData()
routes = Table(
    "saved_routes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("route_name", String),
    Column("created_at", String),
    Column("dataset_id", String),
    Column("request", JSON),
    Column("result", JSON),
)
engine = create_engine("sqlite:///" + os.getenv("ROUTEWISE_DB", "routewise.db"))


class Save(BaseModel):
    route_name: str = Field(min_length=1, max_length=80, pattern=r"\S")
    request: Plan
    dataset_id: str


def export(row):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(
        [
            "route",
            "created_utc",
            "algorithm",
            "order",
            "from",
            "to",
            "distance_m",
            "roads",
        ]
    )
    for key in ["original", "final"]:
        candidate = row["result"][key]
        for i, leg in enumerate(candidate["segments"]):
            cells = [
                row["route_name"],
                row["created_at"],
                row["request"]["algorithm"],
                key,
                *candidate["order"][i : i + 2],
                leg["distance_m"],
                " ".join(leg["edge_ids"]),
            ]
            writer.writerow(
                [
                    "'" + v
                    if isinstance(v, str)
                    and v.lstrip().startswith(("=", "+", "-", "@"))
                    else v
                    for v in cells
                ]
            )
    return Response(
        stream.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="route.csv"'},
    )


def router(dataset_id, calculate):
    api = APIRouter(prefix="/api/history")

    def prepare(body):
        if body.dataset_id != dataset_id:
            raise HTTPException(409, "Network changed. Refresh the planner.")
        result = calculate(body.request)
        if result["final"]["error"]:
            raise HTTPException(422, "Cannot save an incomplete route")
        return dict(
            route_name=body.route_name.strip(),
            dataset_id=dataset_id,
            created_at=datetime.now(timezone.utc).isoformat(),
            request=body.request.model_dump(),
            result=result,
        )

    @api.post("", status_code=201)
    def save(body: Save):
        row = prepare(body)
        with engine.begin() as db:
            row["id"] = db.execute(routes.insert().values(**row)).inserted_primary_key[
                0
            ]
        return row

    @api.post("/export")
    def download(body: Save):
        return export(prepare(body))

    @api.get("")
    def history():
        with engine.connect() as db:
            return [
                dict(r)
                for r in db.execute(
                    select(routes).order_by(routes.c.id.desc())
                ).mappings()
            ]

    @api.get("/{route_id}")
    def read(route_id: int):
        with engine.connect() as db:
            row = (
                db.execute(select(routes).where(routes.c.id == route_id))
                .mappings()
                .first()
            )
        if not row:
            raise HTTPException(404, "Saved route not found")
        return dict(row)

    @api.delete("/{route_id}")
    def delete(route_id: int):
        with engine.begin() as db:
            if not db.execute(routes.delete().where(routes.c.id == route_id)).rowcount:
                raise HTTPException(404, "Saved route not found")
        return {"deleted": route_id}

    @api.get("/{route_id}/export")
    def csv_file(route_id: int):
        return export(read(route_id))

    return api
