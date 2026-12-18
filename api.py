"""API HTTP optionnelle (FastAPI) d'archive-atlas.

    pip install -r requirements.txt
    uvicorn api:app --reload
"""
import os

try:
    from fastapi import FastAPI, HTTPException
except ImportError as e:  # pragma: no cover
    raise SystemExit(
        "FastAPI n'est pas installé : pip install -r requirements.txt") from e

from atlas import model, search, selections

DB = os.environ.get("ARCHIVE_ATLAS_DB", "archive-atlas.db")
app = FastAPI(title="Syntropie archive-atlas")


@app.get("/search")
def rechercher(q: str, debut: int | None = None, fin: int | None = None):
    db = model.ouvrir(DB)
    try:
        return search.rechercher(db, q, debut, fin)
    finally:
        db.close()


@app.get("/resources/{rid}/neighbors")
def voisins(rid: str):
    db = model.ouvrir(DB)
    try:
        return search.voisins(db, rid)
    finally:
        db.close()


@app.get("/timeline")
def timeline():
    db = model.ouvrir(DB)
    try:
        return search.frise(db)
    finally:
        db.close()


@app.get("/selections/{sid}/export")
def exporter(sid: int):
    db = model.ouvrir(DB)
    try:
        return selections.exporter(db, sid, public=True)
    finally:
        db.close()
