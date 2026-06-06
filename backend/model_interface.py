"""
Abstract model interface.

The model consumes a time series and produces, for each input time point,
a vector of output values and a natural-language explanation.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ModelOutput:
    run_id: str
    segment_id: str
    input_values: list[float]
    predicted_values: list[list[float]]
    explanations: list[str]
    timestamps: list[float] = field(default_factory=list)
    pred_mins: list[float] = field(default_factory=list)
    pred_maxs: list[float] = field(default_factory=list)
    pred_next: list[float] = field(default_factory=list)


class Model(ABC):
    """Abstract interface for the prediction model."""

    @abstractmethod
    async def predict(
        self, segment_id: str, timestamps: list[float], values: list[float]
    ) -> ModelOutput:
        ...
