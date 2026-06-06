"""
Abstract database interface for data segments, plus a JSON-file mockup.
"""

import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from data_generator import SegmentData, generate_segment


@dataclass
class SegmentMeta:
    id: str
    name: str
    record_count: int


class DataSegmentDB(ABC):
    """Abstract interface for segment storage."""

    @abstractmethod
    def list_segments(self) -> list[SegmentMeta]:
        ...

    @abstractmethod
    def get_segment(self, segment_id: str) -> SegmentData:
        ...


class JsonFileDB(DataSegmentDB):
    """Stores segment index in a JSON file and each segment in its own JSON file."""

    def __init__(self, data_dir: str = "data"):
        self._data_dir = Path(data_dir)
        self._segments_dir = self._data_dir / "segments"
        self._index_path = self._data_dir / "segments_index.json"
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._segments_dir.mkdir(parents=True, exist_ok=True)

    def list_segments(self) -> list[SegmentMeta]:
        if not self._index_path.exists():
            return []
        with open(self._index_path) as f:
            raw = json.load(f)
        return [SegmentMeta(**item) for item in raw]

    def get_segment(self, segment_id: str) -> SegmentData:
        path = self._segments_dir / f"{segment_id}.json"
        if not path.exists():
            raise KeyError(f"Segment {segment_id} not found")
        with open(path) as f:
            raw = json.load(f)
        return SegmentData(
            id=raw["id"],
            name=raw["name"],
            timestamps=raw["timestamps"],
            values=raw["values"],
            length=raw["length"],
        )

    def insert_segment(self, segment: SegmentData) -> None:
        index = self.list_segments() if self._index_path.exists() else []
        index.append(SegmentMeta(id=segment.id, name=segment.name, record_count=segment.length))

        with open(self._index_path, "w") as f:
            json.dump([item.__dict__ for item in index], f, indent=2)

        with open(self._segments_dir / f"{segment.id}.json", "w") as f:
            json.dump(
                {
                    "id": segment.id,
                    "name": segment.name,
                    "timestamps": segment.timestamps,
                    "values": segment.values,
                    "length": segment.length,
                },
                f,
                indent=2,
            )

    def seed(self, count: int = 5) -> None:
        for i in range(count):
            seg_id = f"seg_{i + 1:03d}"
            name = f"Mock Segment {i + 1}"
            segment = generate_segment(seg_id, name)
            self.insert_segment(segment)
