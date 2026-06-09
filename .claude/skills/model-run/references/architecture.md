# Architecture Reference

## File layout

```
backend/model_interface.py   ← Abstract Model base class + ModelOutput dataclass
backend/mock_model.py        ← Mockup implementation (linear-trend extrapolation)
backend/server.py             ← Wires model into FastAPI; stores results in memory
```

## ModelOutput fields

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

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/segments` | List available data segments |
| GET | `/api/segments/{id}` | Fetch a segment's full time series |
| POST | `/api/segments/{id}/run` | Run model on a segment → returns run results |
| GET | `/api/results/{run_id}/explain/{idx}` | Fetch explanation for one time index |
