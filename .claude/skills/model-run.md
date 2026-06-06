---
name: model-run
description: Run the prediction model on data segments, inspect results, swap model implementations, and debug model output.
metadata:
  trigger: model|prediction|inference|mockup model|real model
---

# Model Run Skill

## Overview

The model subsystem consumes a time-series data segment and produces, for each
input time point, a vector of predicted values (next 10 steps) and a
natural-language explanation of why those values were predicted.

## Architecture

```
backend/model_interface.py   ← Abstract Model base class + ModelOutput dataclass
backend/mock_model.py        ← Mockup implementation (linear-trend extrapolation)
backend/server.py             ← Wires model into FastAPI; stores results in memory
```

### ModelOutput fields

| Field | Type | Description |
|---|---|---|
| `run_id` | `str` | Unique ID for this run |
| `segment_id` | `str` | Which segment was used |
| `input_values` | `list[float]` | The original input series |
| `predicted_values` | `list[list[float]]` | One 10-element vector per time point |
| `explanations` | `list[str]` | One explanation string per time point |
| `timestamps` | `list[float]` | Unix timestamps for each point |
| `pred_mins` | `list[float]` | Min of each prediction vector (for band plot) |
| `pred_maxs` | `list[float]` | Max of each prediction vector (for band plot) |
| `pred_next` | `list[float]` | First element of each prediction vector |

## Running the server

```bash
cd backend
pip install -r requirements.txt
python init_db.py          # seed mockup data (one-time)
python server.py           # starts on http://127.0.0.1:8000
```

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/segments` | List available data segments |
| GET | `/api/segments/{id}` | Fetch a segment's full time series |
| POST | `/api/segments/{id}/run` | Run model on a segment → returns run results |
| GET | `/api/results/{run_id}/explain/{idx}` | Fetch explanation for one time index |

## Replacing the mockup model

To swap in a real model:

1. Create a new class implementing `model_interface.Model`
2. Implement `async def predict(self, segment_id, timestamps, values) -> ModelOutput`
3. Update the wiring in `server.py`:
   ```python
   from your_model import YourModel
   model: Model = YourModel()
   ```

The rest of the application (server endpoints, frontend) stays unchanged — they
depend only on `ModelOutput`, not on any specific implementation.

## Current mockup behavior

- Uses `numpy.polyfit` (degree-1) on the last 30 points
- Extrapolates the linear trend 10 steps forward
- For the first 10 points (insufficient history), holds the current value constant
- Classifies trend as "rising", "falling", or "stable" based on slope threshold (0.005)

## Common tasks

### Inspecting a model run result

```python
from server import results
output = results["<run_id>"]
print(output.explanations[100])          # explanation at index 100
print(output.predicted_values[100][:5])  # first 5 predicted values at index 100
```

### Testing a model change

1. Modify the model class
2. Restart the server
3. Run the model on a segment via the UI or curl:
   ```bash
   curl -X POST http://127.0.0.1:8000/api/segments/seg_001/run | python -m json.tool | head -40
   ```
4. Check the explanation endpoint:
   ```bash
   curl http://127.0.0.1:8000/api/results/<run_id>/explain/500
   ```

### Adding a new model implementation

The only requirement is `ModelOutput`. Make sure:
- `predicted_values[i]` has the same length for all `i`
- `explanations` has the same length as `input_values`
- `pred_mins`, `pred_maxs`, `pred_next` are included (used by the plot band)
