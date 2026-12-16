"""Persist both request and computed result so reopening preserves measured values."""

import csv
import hashlib
import io
import os
import re
import secrets
from datetime import datetime, timezone
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Request, Response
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
    text,
)
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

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
# Keep the local, single-user schema compatible with existing SQLite files.
visitors = Table(
    "routewise_visitor_routes",
    MetaData(),
    *(Column(c.name, c.type, primary_key=c.primary_key) for c in routes.columns),
    Column("owner_hash", String(64), nullable=False, index=True),
)
hosted = os.getenv("VERCEL") == "1" or os.getenv("ROUTEWISE_HOSTED") == "1"
engine = (
    None
    if hosted
    else create_engine("sqlite:///" + os.getenv("ROUTEWISE_DB", "routewise.db"))
)


def postgres_url(value):
    url = make_url(value)
    if url.get_backend_name() not in {"postgres", "postgresql"}:
        raise ValueError("Expected a PostgreSQL connection")
    return url.set(drivername="postgresql+psycopg")


@lru_cache(maxsize=1)
def cloud_engine():
    """Initialize once per worker. Neon handles connection pooling."""
    value = os.getenv("DATABASE_URL")
    if not value:
        raise HTTPException(
            503, "History is unavailable. You can still export a trip as CSV."
        )
    db = create_engine(
        postgres_url(value),
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 8, "prepare_threshold": None},
    )
    with db.begin() as connection:
        # Serialize first-use table creation across simultaneous cold starts.
        connection.execute(text("SELECT pg_advisory_xact_lock(879813426)"))
        visitors.metadata.create_all(connection)
    return db


def storage(request: Request, response: Response):
    """Scope all hosted history operations to one anonymous browser."""
    response.headers["Cache-Control"] = "private, no-store"
    if not hosted:
        return engine, routes, True
    key = "__Host-routewise"
    token = request.cookies.get(key, "")
    if not re.fullmatch(r"[a-f0-9]{64}", token):
        token = secrets.token_hex(32)
        response.set_cookie(
            key,
            token,
            secure=True,
            httponly=True,
            samesite="strict",
            max_age=365 * 86400,
            path="/",
        )
    owner = hashlib.sha256(token.encode()).hexdigest()
    return cloud_engine(), visitors, owner


def scope(table, owner):
    return table.c.owner_hash == owner if table is visitors else True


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
        headers={
            "Cache-Control": "private, no-store",
            "Content-Disposition": 'attachment; filename="route.csv"',
        },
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
    def save(body: Save, store=Depends(storage)):
        row = prepare(body)
        database, table, owner = store
        values = {**row, "owner_hash": owner} if table is visitors else row
        with database.begin() as db:
            row["id"] = db.execute(
                table.insert().values(**values)
            ).inserted_primary_key[0]
        return row

    @api.post("/export")
    def download(body: Save):
        return export(prepare(body))

    def query(table, owner):
        # Include only public fields, never the visitor hash.
        return select(*(table.c[key] for key in routes.c.keys())).where(
            scope(table, owner)
        )

    @api.get("")
    def history(store=Depends(storage)):
        database, table, owner = store
        statement = query(table, owner).order_by(table.c.id.desc())
        if table is visitors:
            statement = statement.limit(50)
        with database.connect() as db:
            return [dict(r) for r in db.execute(statement).mappings()]

    @api.get("/{route_id}")
    def read(route_id: int, store=Depends(storage)):
        database, table, owner = store
        with database.connect() as db:
            row = (
                db.execute(query(table, owner).where(table.c.id == route_id))
                .mappings()
                .first()
            )
        if not row:
            raise HTTPException(404, "Saved route not found")
        return dict(row)

    @api.delete("/{route_id}")
    def delete(route_id: int, store=Depends(storage)):
        database, table, owner = store
        with database.begin() as db:
            statement = table.delete().where(
                table.c.id == route_id, scope(table, owner)
            )
            if not db.execute(statement).rowcount:
                raise HTTPException(404, "Saved route not found")
        return {"deleted": route_id}

    @api.get("/{route_id}/export")
    def csv_file(route_id: int, store=Depends(storage)):
        return export(read(route_id, store))

    return api
