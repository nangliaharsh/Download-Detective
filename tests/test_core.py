from pathlib import Path
from app.scanner import category_for
from app.analyzer import analyze

def test_categories():
    assert category_for(Path("photo.jpg")) == "Images"
    assert category_for(Path("archive.zip")) == "Archives"
    assert category_for(Path("main.py")) == "Code"

def test_duplicate_group():
    files = [
        {"path":"a.txt","name":"a.txt","size":10,"hash":"abc","category":"Documents","modified":"2020-01-01T00:00:00+00:00"},
        {"path":"b.txt","name":"b.txt","size":10,"hash":"abc","category":"Documents","modified":"2020-01-01T00:00:00+00:00"},
    ]
    result = analyze(files)
    assert len(result["duplicates"]) == 1
    assert result["duplicates"][0]["count"] == 2
