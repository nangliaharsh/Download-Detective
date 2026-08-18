from pathlib import Path
from datetime import datetime, timezone
import shutil
from .database import add_action, mark_undone
from .config import MAX_UNDO_ITEMS

try:
    from send2trash import send2trash
except ImportError:
    send2trash = None

def _safe_destination(root: Path, category: str, source: Path):
    destination_dir = root / "_Detective_Archive" / category
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / source.name
    if destination.exists():
        stem, suffix = source.stem, source.suffix
        i = 2
        while destination.exists():
            destination = destination_dir / f"{stem} ({i}){suffix}"
            i += 1
    return destination

def execute(action: str, paths: list[str], root: str, category="Reviewed"):
    results = []
    base = Path(root).expanduser().resolve()
    for raw in paths[:MAX_UNDO_ITEMS]:
        source = Path(raw).expanduser().resolve()
        if not source.exists() or not source.is_file():
            results.append({"path": raw, "status": "skipped", "reason": "File no longer exists."})
            continue
        try:
            if action in {"archive", "organize"}:
                dest = _safe_destination(base, category, source)
                shutil.move(str(source), str(dest))
                aid = add_action(action, str(source), str(dest), datetime.now(timezone.utc).isoformat())
                results.append({"path": raw, "status": "moved", "destination": str(dest), "action_id": aid})
            elif action == "delete":
                if send2trash is None:
                    results.append({"path": raw, "status": "blocked", "reason": "send2trash is unavailable; safe deletion is disabled."})
                    continue
                send2trash(str(source))
                aid = add_action(action, str(source), None, datetime.now(timezone.utc).isoformat())
                results.append({"path": raw, "status": "recycled", "action_id": aid})
        except (OSError, shutil.Error) as exc:
            results.append({"path": raw, "status": "error", "reason": str(exc)})
    return results

def undo(action_record):
    if action_record["undone"]:
        return {"status": "skipped", "reason": "Action was already undone."}
    src = Path(action_record["source"])
    dest = action_record["destination"]
    if not dest:
        return {"status": "info", "reason": "Recycle-bin restore is handled by the operating system."}
    dest = Path(dest)
    if not dest.exists():
        return {"status": "error", "reason": "Destination no longer exists."}
    src.parent.mkdir(parents=True, exist_ok=True)
    if src.exists():
        return {"status": "error", "reason": "Original location is occupied."}
    shutil.move(str(dest), str(src))
    mark_undone(action_record["id"])
    return {"status": "restored", "path": str(src)}
