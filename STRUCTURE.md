# Architecture Notes

## Modules

- `scanner.py`: filesystem traversal, metadata and selective hashing
- `analyzer.py`: duplicate, size, age and category analysis
- `actions.py`: reversible organization and safe recycle behavior
- `database.py`: local SQLite persistence
- `main.py`: FastAPI API layer
- `static/`: dependency-free dashboard

## Key engineering choices

### SHA-256 duplicates
Filename and size alone can produce false positives. Hashing same-size candidates gives a much stronger identity signal.

### Selective hashing
Hashing every large directory is expensive. The scanner first groups by file size and hashes only groups with multiple files.

### Review-first
The scanner never modifies the filesystem. Actions require explicit user selection.

### Archive over delete
The default action moves selected files into `_Detective_Archive`. This reduces the risk of accidental loss.

### Local-first
No file contents, names or paths are sent to a remote service.

### Known limitation
Stale detection currently uses modification time, not actual user-open/access activity. A future version should use event-driven activity signals where the operating system/browser exposes them reliably.
