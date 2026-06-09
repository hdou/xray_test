# Model Replacement

## Current mockup behavior

- Uses `numpy.polyfit` (degree-1) on the last 30 points
- Extrapolates the linear trend 10 steps forward
- For the first 10 points (insufficient history), holds the current value constant
- Classifies trend as "rising", "falling", or "stable" based on slope threshold (0.005)

## Swapping in a real model

1. Create a new class implementing `model_interface.Model`
2. Implement `async def predict(self, segment_id, timestamps, values) -> ModelOutput`
3. Update the wiring in `server.py`:
   ```python
   from your_model import YourModel
   model: Model = YourModel()
   ```

The rest of the application (server endpoints, frontend) stays unchanged — they
depend only on `ModelOutput`, not on any specific implementation.

## Adding a new model implementation

The only requirement is `ModelOutput`. Make sure:
- `predicted_values[i]` has the same length for all `i`
- `explanations` has the same length as `input_values`
- `pred_mins`, `pred_maxs`, `pred_next` are included (used by the plot band)
