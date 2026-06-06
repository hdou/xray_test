"""
Mockup time series generator.

Each segment is a sum of 2-3 sine waves with random frequencies, amplitudes,
and phases, plus Gaussian noise. Length varies around a mean of ~1 hour
(3600 seconds) using a normal distribution clipped to [600, 7200].
"""

import math
import random
import time
from dataclasses import dataclass, field


@dataclass
class SegmentData:
    id: str
    name: str
    timestamps: list[float] = field(default_factory=list)
    values: list[float] = field(default_factory=list)
    length: int = 0


def _random_length() -> int:
    mean = 3600
    std = 600
    length = int(random.gauss(mean, std))
    return max(600, min(7200, length))


def generate_segment(segment_id: str, name: str) -> SegmentData:
    length = _random_length()
    n_freqs = random.choice([2, 2, 3])

    components = []
    for _ in range(n_freqs):
        freq = random.uniform(0.002, 0.05)
        amplitude = random.uniform(1.0, 10.0)
        phase = random.uniform(0, 2 * math.pi)
        components.append((freq, amplitude, phase))

    noise_std = random.uniform(0.5, 2.0)

    base_ts = time.time()
    timestamps = []
    values = []

    for i in range(length):
        ts = base_ts + i
        value = sum(
            amp * math.sin(2 * math.pi * freq * i + phase)
            for freq, amp, phase in components
        )
        value += random.gauss(0, noise_std)
        timestamps.append(ts)
        values.append(round(value, 4))

    return SegmentData(
        id=segment_id,
        name=name,
        timestamps=timestamps,
        values=values,
        length=length,
    )
