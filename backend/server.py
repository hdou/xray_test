"""
FastAPI web server for the time-series analysis application.

Endpoints:
  GET  /api/segments                         – list available data segments
  GET  /api/segments/{id}                    – fetch a segment's time series
  POST /api/segments/{id}/run                – run the model on a segment
  GET  /api/results/{run_id}/explain/{idx}   – fetch explanation for one time point
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from db import JsonFileDB, DataSegmentDB
from model_interface import Model, ModelOutput
from mock_model import MockModel

app = FastAPI(title="Time Series Analysis")

# --- Wiring ----------------------------------------------------------------
db: DataSegmentDB = JsonFileDB(data_dir=str(Path(__file__).resolve().parent / "data"))
model: Model = MockModel()
results: dict[str, ModelOutput] = {}


# --- API -------------------------------------------------------------------

@app.get("/api/segments")
async def list_segments():
    segments = db.list_segments()
    return [
        {"id": s.id, "name": s.name, "record_count": s.record_count}
        for s in segments
    ]


@app.get("/api/segments/{segment_id}")
async def get_segment(segment_id: str):
    try:
        seg = db.get_segment(segment_id)
    except KeyError:
        raise HTTPException(404, f"Segment {segment_id} not found")
    return {
        "id": seg.id,
        "name": seg.name,
        "timestamps": seg.timestamps,
        "values": seg.values,
        "length": seg.length,
    }


@app.post("/api/segments/{segment_id}/run")
async def run_model(segment_id: str):
    try:
        seg = db.get_segment(segment_id)
    except KeyError:
        raise HTTPException(404, f"Segment {segment_id} not found")

    output = await model.predict(seg.id, seg.timestamps, seg.values)
    results[output.run_id] = output

    return {
        "run_id": output.run_id,
        "segment_id": output.segment_id,
        "timestamps": output.timestamps,
        "input_values": output.input_values,
        "predicted_values": output.predicted_values,
        "pred_mins": output.pred_mins,
        "pred_maxs": output.pred_maxs,
        "pred_next": output.pred_next,
    }


@app.get("/api/results/{run_id}/explain/{time_index}")
async def get_explanation(run_id: str, time_index: int):
    output = results.get(run_id)
    if output is None:
        raise HTTPException(404, f"Run {run_id} not found")
    if time_index < 0 or time_index >= len(output.explanations):
        raise HTTPException(404, f"Time index {time_index} out of range")

    return {
        "run_id": run_id,
        "time_index": time_index,
        "timestamp": output.timestamps[time_index],
        "input_value": output.input_values[time_index],
        "predicted_vector": output.predicted_values[time_index],
        "explanation": output.explanations[time_index],
    }


# --- Static frontend -------------------------------------------------------

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"


@app.get("/")
async def serve_index():
    return FileResponse(frontend_dir / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
