# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""The human controller: a simple rule on Earth, and the mirror.

CLASSICAL toy, stdlib only. The "human" here is a control rule,
not a person or a brain: at each step it measures the visibility
V, and when V falls below a frozen threshold it acts. The rule is
deliberately simple — measure, compare to the threshold, correct
by a fixed gain from the last measurement. No learning, no model
of a brain, no claim about any real human.

Earth labelling: one control step is labelled "one measurement".
No physical time unit is used anywhere in this package; the drive
frequency is in cycles per step (dimensionless). No claim is made
about how fast a real human reacts, about body clocks, or about
any physical Earth/star coupling.

The mirror (from the frame-lab concept, re-implemented here in
stdlib math): the wave is a slide state
psi(theta) = cos(theta)|stored> + sin(theta)|kernel> with
D = cos^2(theta) and C = sin^2(theta). The mirror is
theta -> pi/2 - theta: it swaps D and C exactly, and mirror twice
returns the state (involution). The opposite is theta + pi/2: it
also swaps D and C, but the wave is orthogonal to its opposite
(cross term 0) and NOT orthogonal to its mirror image (cross term
sin(2*theta)). In this package the slide angle is set from the
controlled pair: D is the first path's share of the intensity,
C the other path's share. The mirror therefore swaps the two
paths' intensity weights — and, because visibility is symmetric
in the two paths, it leaves V unchanged.
"""

from __future__ import annotations

import math

# --- The controller's frozen rule (fixed before measuring) ---
V_THRESH = 0.85    # act when the measured V falls below this
RECALL_V = 0.85    # dwell: fraction of steps with V >= this
KAPPA = 0.8        # correction gain: fraction of the measured error removed
STEP_LABEL = "one measurement"  # Earth labelling: one control step is this


def earth_label(step: int) -> str:
    """Earth labelling for a control step: one measurement on Earth."""
    return f"measurement #{int(step)} on Earth"


def decide(v: float) -> bool:
    """Act (True) when the measured visibility falls below threshold."""
    return float(v) < V_THRESH


def correction(error: float, kappa: float = KAPPA) -> float:
    """Phase correction from a measured relative-phase error.

    The correction removes `kappa` of the error. kappa < 1, so a
    single correction never removes the whole error.
    """
    return float(kappa) * float(error)


def wrap_phase(x: float) -> float:
    """Wrap an angle to (-pi, pi]."""
    return (float(x) + math.pi) % (2.0 * math.pi) - math.pi


# --- The slide state and the mirror (frame-lab concept, stdlib) ---

def d_of(theta: float) -> float:
    """Self-determination factor D = cos^2(theta)."""
    return float(math.cos(float(theta)) ** 2)


def c_of(theta: float) -> float:
    """Love/concurrence factor C = sin^2(theta)."""
    return float(math.sin(float(theta)) ** 2)


def slide_state(theta: float) -> tuple[float, float]:
    """psi(theta) = (cos(theta), sin(theta))."""
    t = float(theta)
    return (math.cos(t), math.sin(t))


def slide_from_amplitudes(a1: complex, a2: complex) -> dict:
    """Slide angle set from a controlled pair's intensities.

    D is the first path's share of the total intensity, C the
    other path's share; theta = acos(sqrt(D)).
    """
    i1 = abs(a1) ** 2
    i2 = abs(a2) ** 2
    tot = i1 + i2
    if tot == 0.0:
        raise ValueError("slide needs nonzero intensity")
    d = i1 / tot
    c = i2 / tot
    return {"theta": math.acos(math.sqrt(d)), "d": d, "c": c}


def mirror(theta: float) -> float:
    """Reflection across the diagonal: theta -> pi/2 - theta.

    Swaps D and C exactly.
    """
    return float(math.pi / 2.0 - float(theta))


def opposite(theta: float) -> float:
    """Antipode: theta -> theta + pi/2. Also swaps D and C."""
    return float(float(theta) + math.pi / 2.0)


def mirror_observe(theta: float) -> dict:
    """What the observer through the mirror reads: the swapped (D, C)."""
    m = mirror(theta)
    return {
        "theta": float(theta),
        "mirror_theta": m,
        "d_direct": d_of(theta),
        "c_direct": c_of(theta),
        "d_through_mirror": d_of(m),
        "c_through_mirror": c_of(m),
    }


def self_cycle(theta: float) -> float:
    """Observe through the mirror, then feed it back: mirror(mirror(theta))."""
    return mirror(mirror(theta))


def cross_term(theta_a: float, theta_b: float) -> float:
    """Interference cross term <psi_a|psi_b> = cos(theta_a - theta_b)."""
    return float(math.cos(float(theta_a) - float(theta_b)))


def mirror_vs_opposite(theta: float) -> dict:
    """The measured distinction between the mirror image and the opposite.

    - Both swap D and C exactly.
    - The wave is orthogonal to its opposite (cross term 0, exact).
    - The wave is NOT orthogonal to its mirror image:
      cross term sin(2*theta).
    """
    m = mirror(theta)
    o = opposite(theta)
    return {
        "theta": float(theta),
        "d_mirror": d_of(m),
        "d_opposite": d_of(o),
        "c_mirror": c_of(m),
        "c_opposite": c_of(o),
        "cross_with_mirror": cross_term(theta, m),
        "cross_with_opposite": cross_term(theta, o),
        "cross_with_mirror_expected": float(math.sin(2.0 * float(theta))),
    }
