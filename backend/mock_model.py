"""
Mockup model: for each time point, fits a linear trend over recent history
and extrapolates the next 10 values. Produces a plain-English explanation
per time point describing the trend direction and magnitude.
"""

import uuid
import numpy as np
from model_interface import Model, ModelOutput


class MockModel(Model):
    """Predicts next 10 values by extrapolating a local linear trend."""

    def __init__(self, history_window: int = 30, predict_steps: int = 10):
        self._history_window = history_window
        self._predict_steps = predict_steps
        self._min_history = 10

    async def predict(
        self, segment_id: str, timestamps: list[float], values: list[float]
    ) -> ModelOutput:
        n = len(values)
        run_id = uuid.uuid4().hex[:12]
        all_predictions: list[list[float]] = []
        explanations: list[str] = []

        for i in range(n):
            if i < self._min_history:
                pred = [values[i]] * self._predict_steps
                expl = (
                    f"t={i}: insufficient history ({i + 1} points, need "
                    f"{self._min_history}); holding current value constant."
                )
            else:
                window = min(self._history_window, i)
                x = np.arange(window, dtype=float)
                y = np.array(values[i - window : i], dtype=float)
                slope, intercept = np.polyfit(x, y, 1)

                future_x = np.arange(window, window + self._predict_steps, dtype=float)
                pred = (slope * future_x + intercept).tolist()
                pred = [round(v, 4) for v in pred]

                if slope > 0.005:
                    trend_dir = "rising"
                elif slope < -0.005:
                    trend_dir = "falling"
                else:
                    trend_dir = "stable"

                expl = (
                    f"t={i}: {window}-point window shows {trend_dir} trend "
                    f"(slope={slope:.4f}/step). Projecting next "
                    f"{self._predict_steps} values along this trajectory."
                )

            all_predictions.append(pred)
            explanations.append(expl)

        # Compute band (min/max) for each prediction vector
        pred_mins = [min(p) for p in all_predictions]
        pred_maxs = [max(p) for p in all_predictions]
        pred_next = [p[0] for p in all_predictions]

        return ModelOutput(
            run_id=run_id,
            segment_id=segment_id,
            input_values=values,
            predicted_values=all_predictions,
            explanations=explanations,
            timestamps=timestamps,
            pred_mins=pred_mins,
            pred_maxs=pred_maxs,
            pred_next=pred_next,
        )
