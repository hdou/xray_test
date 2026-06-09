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

See [references/architecture.md](references/architecture.md) for the full
architecture, ModelOutput schema, and API endpoint reference.

## Running the server

```bash
cd backend
pip install -r requirements.txt
python init_db.py          # seed mockup data (one-time)
python server.py           # starts on http://127.0.0.1:8000
```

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

### Replacing the mockup model

See [references/model-replacement.md](references/model-replacement.md) for
detailed instructions on swapping implementations and adding new models.
