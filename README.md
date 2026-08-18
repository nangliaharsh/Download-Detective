# Download Detective

A local-first Python application that analyzes a Downloads folder, explains clutter, and lets users safely organize files with review-before-action and undo support.

## Highlights

- Recursive file scanning
- SHA-256 duplicate detection
- Large-file detection
- Potentially stale-file detection
- File-type/category analytics
- Human-readable recommendations with confidence
- Review-before-action workflow
- Safe organize/archive/delete actions
- Undo for recent actions
- SQLite local index
- FastAPI backend
- Polished browser dashboard
- No cloud upload and no AI dependency

## Run

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

By default the app scans the current user's Downloads folder. You can also enter another local folder in the UI.

## Safety

Download Detective never performs destructive actions during scanning. Actions are only performed after explicit confirmation. Delete uses the OS recycle bin when `send2trash` is available; otherwise deletion is blocked by default. Undo restores files moved by the app when the source/destination are still available.

## Architecture

```text
Browser UI
   |
   v
FastAPI
   |
   +--> Scanner ---------> File metadata
   |
   +--> Analyzer --------> duplicates / large / stale / categories
   |
   +--> SQLite ----------> scan + action metadata
   |
   +--> Action Manager --> organize / archive / recycle / undo
```

## Project structure

```text
download-detective/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── scanner.py
│   ├── analyzer.py
│   ├── actions.py
│   └── static/
│       ├── index.html
│       ├── app.js
│       └── styles.css
├── tests/
│   └── test_core.py
├── requirements.txt
├── DEMO_SCRIPT.md
└── .gitignore
```

## Future roadmap

1. Event-driven monitoring with watchdog
2. More precise file activity signals
3. Configurable rules per folder/extension
4. Richer restore metadata
5. Optional local semantic classification
6. Performance improvements for very large directories

## Design principle

**Detect → Explain → Review → Confirm → Act → Undo**
