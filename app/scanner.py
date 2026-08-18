from pathlib import Path
from datetime import datetime, timezone
import hashlib
import mimetypes

def _sha256(path: Path, chunk_size=1024 * 1024):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()

def category_for(path: Path):
    ext = path.suffix.lower()
    groups = {
        "Documents": {".pdf",".doc",".docx",".txt",".md",".rtf",".csv",".xlsx",".xls",".ppt",".pptx"},
        "Images": {".png",".jpg",".jpeg",".gif",".webp",".bmp",".svg",".tiff"},
        "Videos": {".mp4",".mkv",".mov",".avi",".webm",".flv"},
        "Audio": {".mp3",".wav",".flac",".aac",".m4a",".ogg"},
        "Archives": {".zip",".rar",".7z",".tar",".gz",".bz2"},
        "Code": {".py",".js",".ts",".jsx",".tsx",".java",".cpp",".c",".cs",".go",".rs",".html",".css",".json"},
        "Installers": {".exe",".msi",".dmg",".pkg",".deb",".rpm",".apk"},
    }
    for name, extensions in groups.items():
        if ext in extensions:
            return name
    return "Other"

def scan(root: str):
    base = Path(root).expanduser().resolve()
    if not base.exists() or not base.is_dir():
        raise ValueError("The selected folder does not exist or is not a directory.")

    rows = []
    for p in base.rglob("*"):
        try:
            if not p.is_file() or p.is_symlink():
                continue
            stat = p.stat()
            modified = datetime.fromtimestamp(stat.st_mtime, timezone.utc)
            rows.append({
                "path": str(p),
                "name": p.name,
                "extension": p.suffix.lower() or "[none]",
                "size": stat.st_size,
                "modified": modified.isoformat(),
                "mime": mimetypes.guess_type(p.name)[0] or "application/octet-stream",
                "category": category_for(p),
                "hash": None,
            })
        except (OSError, PermissionError):
            continue

    # Hash only files that have at least one same-size candidate.
    by_size = {}
    for row in rows:
        by_size.setdefault(row["size"], []).append(row)
    for candidates in by_size.values():
        if len(candidates) > 1:
            for row in candidates:
                try:
                    row["hash"] = _sha256(Path(row["path"]))
                except (OSError, PermissionError):
                    row["hash"] = None
    return base, rows
