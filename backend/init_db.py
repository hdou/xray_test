"""Seed the mockup database with generated time-series segments."""

from pathlib import Path
from db import JsonFileDB

if __name__ == "__main__":
    db = JsonFileDB(data_dir=str(Path(__file__).resolve().parent / "data"))
    db.seed(count=5)
    segments = db.list_segments()
    print(f"Seeded {len(segments)} segments:")
    for s in segments:
        print(f"  {s.id}: {s.name} ({s.record_count} records)")
