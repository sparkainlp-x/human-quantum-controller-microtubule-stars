# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""The stellar-style drive: a slow periodic disturbance, a model.

CLASSICAL toy, stdlib only. The drive is a model signal, not
stellar data: a slow multi-mode oscillation in the style of
stellar pulsation, used here the way the microtubule-stars model
uses it — a slow global modulation applied to a fast local wave
state. No claim is made that stars influence a brain, or that any
physical coupling exists between a star and a microtubule.

The drive shifts the other path's phase by

    delta(t) = epsilon * sum(a * sin(2 * pi * f * t + p0)),

over the drive modes (amplitude, frequency, phase0). The frequency
f is in cycles per step (dimensionless): one step is one
measurement, and no physical time unit is used anywhere. The
default mode (1.0, 0.002, 0.0) has a period of 500 steps, far
slower than the controller's own cycle (one correction per step),
which is what makes the drive trackable by a lag-1 rule and the
per-step phase noise untrackable. That separation — slow drive
vs fast noise — is the point of the model.
"""

from __future__ import annotations

import math

# --- The drive's fixed facts (designed, stated, not measured) ---
DEFAULT_MODES = ((1.0, 0.002, 0.0),)  # (amplitude, cycles per step, phase0)
FREQUENCY_UNIT = "cycles/step"  # dimensionless; one step is one measurement
DRIVE_PERIOD_STEPS = 500  # 1 / 0.002


def drive_value(t: int, modes=DEFAULT_MODES) -> float:
    """Slow multi-mode oscillation at step t. A model, not data."""
    return sum(a * math.sin(2.0 * math.pi * f * float(t) + p0)
               for a, f, p0 in modes)


def drive_phase(t: int, epsilon: float, modes=DEFAULT_MODES) -> float:
    """Phase shift the drive applies at step t, in radians."""
    if epsilon < 0.0:
        raise ValueError("epsilon must be >= 0")
    return float(epsilon) * drive_value(t, modes)


def drive_period_steps(modes=DEFAULT_MODES) -> float:
    """Period of the slowest mode, in steps (1 / frequency)."""
    slowest = min(f for _, f, _ in modes if f > 0.0)
    return 1.0 / slowest


def modes_for_period(period_steps: float):
    """Single-mode drive with the given period, in steps.

    Same amplitude (1.0) and phase (0.0) as the default mode, so
    only the frequency changes: the drive keeps the same strength
    at every period in the sweep. Period 500 is the default mode.
    """
    period = float(period_steps)
    if period <= 0.0:
        raise ValueError("period must be > 0")
    return ((1.0, 1.0 / period, 0.0),)


def max_step_change(epsilon: float, modes=DEFAULT_MODES) -> float:
    """Largest change of the drive phase between adjacent steps.

    For one sine mode of frequency f the exact maximum is
    epsilon * 2 * sin(pi * f): the drive moves by that much, at
    most, from one measurement to the next. A lag-1 correction
    built from the previous step's error is stale by up to this
    much. At epsilon = 0.6 the slow drive (period 500) moves at
    most 0.0075 rad per step; a period-12 drive moves up to
    0.31 rad per step — more than the headline noise scale.
    """
    total = 0.0
    for a, f, _ in modes:
        total += abs(a) * 2.0 * math.sin(math.pi * f)
    return float(epsilon) * total


def describe_drive() -> dict:
    """The drive's facts, in one place, for the report."""
    return {
        "modes": [list(m) for m in DEFAULT_MODES],
        "frequency_unit": FREQUENCY_UNIT,
        "period_steps": DRIVE_PERIOD_STEPS,
        "period_steps_computed": drive_period_steps(),
    }
