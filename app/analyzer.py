from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta
from .config import LARGE_FILE_BYTES, STALE_DAYS

def analyze(files):
    now = datetime.now(timezone.utc)
    duplicate_groups = []
    by_hash = defaultdict(list)

    for f in files:
        if f.get("hash"):
            by_hash[f["hash"]].append(f)

    for digest, group in by_hash.items():
        if len(group) > 1:
            total = sum(x["size"] for x in group)
            duplicate_groups.append({
                "hash": digest,
                "count": len(group),
                "total_size": total,
                "files": group,
                "recommendation": "Keep one copy and archive or remove the redundant copies.",
                "confidence": "Very High",
            })

    large = [
        {**f, "reason": f"File is larger than {LARGE_FILE_BYTES // (1024*1024)} MB.",
         "confidence": "High"}
        for f in files if f["size"] >= LARGE_FILE_BYTES
    ]

    cutoff = now - timedelta(days=STALE_DAYS)
    stale = []
    for f in files:
        try:
            dt = datetime.fromisoformat(f["modified"])
            if dt < cutoff:
                stale.append({**f,
                    "reason": f"Not modified for more than {STALE_DAYS} days.",
                    "confidence": "Medium"})
        except ValueError:
            pass

    categories = Counter(f["category"] for f in files)
    total_bytes = sum(f["size"] for f in files)

    return {
        "duplicates": duplicate_groups,
        "large": large,
        "stale": stale,
        "categories": dict(categories),
        "total_files": len(files),
        "total_bytes": total_bytes,
    }
