from pathlib import Path
from datetime import datetime, timezone
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import DEFAULT_ROOT
from .database import init_db, connect
from .models import ScanRequest, ActionRequest, UndoRequest
from .scanner import scan
from .analyzer import analyze
from .actions import execute, undo

app = FastAPI(title="Download Detective", version="1.0.0")
STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")

_last_scan = {"root": str(DEFAULT_ROOT), "files": [], "analysis": None}

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Download Detective"}

@app.post("/api/scan")
def run_scan(req: ScanRequest):
    global _last_scan
    try:
        root, files = scan(req.root)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    result = analyze(files)
    _last_scan = {"root": str(root), "files": files, "analysis": result}
    from .database import add_scan
    add_scan(str(root), datetime.now(timezone.utc).isoformat(), len(files))
    return {"root": str(root), **result}

@app.get("/api/files")
def files():
    return _last_scan

@app.post("/api/actions")
def actions(req: ActionRequest):
    if not _last_scan["files"]:
        raise HTTPException(status_code=400, detail="Scan a folder first.")
    root = _last_scan["root"]
    valid = {f["path"] for f in _last_scan["files"]}
    paths = [p for p in req.paths if p in valid]
    return {"results": execute(req.action, paths, root)}

@app.post("/api/undo")
def undo_action(req: UndoRequest):
    with connect() as conn:
        if req.action_id is not None:
            row = conn.execute("SELECT * FROM actions WHERE id=?", (req.action_id,)).fetchone()
        else:
            row = conn.execute("SELECT * FROM actions WHERE undone=0 ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="No undoable action found.")
    return undo(dict(row))
