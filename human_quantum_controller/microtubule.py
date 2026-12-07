# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Copied unchanged from bee-superposition-microtubule v0.1.2 (microtubule.py).
"""The microtubule mapping: an explicit geometric analogy, NOT a claim
about real tubulin.

Mapping (geometry only):
  - A microtubule is a hollow cylinder of 13 protofilaments, each a
    chain of tubulin dimers spaced 8 nm apart, with ONE seam where
    the lattice closes on itself.
  - An AXIAL path runs along one protofilament: straight, 0 turns.
    It advances one dimer (8 nm) per step.
  - A HELICAL path wraps around the cylinder: it alternates an axial
    step with a sideways step to the next protofilament -- the
    honeycomb zigzag. It advances one dimer per two steps and wraps
    one protofilament per two steps, so a full wrap (13 sideways
    steps) takes 26 steps and advances 13 dimers (104 nm).
  - The SEAM: when a helical path's sideways steps cross from
    protofilament 12 back to protofilament 0, it crosses the seam.
    Each crossing costs one extra 60-degree turn factor (a designed
    rule of this toy, stated as such). A 6-step helical path makes
    3 sideways steps and never reaches the seam.

What this mapping does NOT claim:
  - Microtubules are NOT honeycomb. Tubulin dimers are not hexagon
    cells; the honeycomb is bee geometry, used here as a lattice on
    which to run a wave toy.
  - No coherence in a living brain is claimed. Orch OR (Penrose &
    Hameroff) is UNPROVEN: no coherence time in a living neuron has
    ever been measured, and the deep-research verdict (Dec 2026) is
    that Orch OR is speculative / not supported on current evidence
    (warm coherence is suggestive in vitro only -- Babcock 2024
    superradiance, Kalra 2023 exciton migration 6.6 nm -- and the
    parameter-free Diosi-Penrose model is excluded by XENONnT 2026).
  - The axial-vs-helical comparison in this toy is a geometric
    statement about turns on a lattice, not a measurement of any
    real microtubule.
"""

from __future__ import annotations

from .honeycomb import NEIGHBOUR_OFFSETS, straight_path, turn_count, zigzag_path
from .superposition import transmission

# --- The mapping's fixed facts (stated, not measured here) ---
PROTOFILAMENTS = 13   # protofilaments around the cylinder
DIMER_NM = 8.0        # axial spacing of one tubulin dimer, in nm
AXIAL_DIRECTION = (1, 0)    # steps along a protofilament
SIDEWAYS_DIRECTION = (0, 1)  # steps to the next protofilament


def axial_path(n_steps: int) -> list[tuple[int, int]]:
    """A path along one protofilament: straight, 0 turns."""
    return straight_path(AXIAL_DIRECTION, n_steps)


def helical_path(n_steps: int) -> list[tuple[int, int]]:
    """A path wrapping around the cylinder: alternating axial and
    sideways steps (the honeycomb zigzag). n_steps - 1 turns."""
    return zigzag_path(n_steps, AXIAL_DIRECTION, SIDEWAYS_DIRECTION)


def axial_advance_nm(n_steps: int) -> float:
    """Axial advance of an axial path: one dimer (8 nm) per step."""
    return float(n_steps * DIMER_NM)


def helical_advance_nm(n_steps: int) -> float:
    """Axial advance of a helical path: one dimer per two steps
    (only the axial steps advance along the cylinder)."""
    up_steps = (n_steps + 1) // 2
    return float(up_steps * DIMER_NM)


def sideways_steps(n_steps: int) -> int:
    """Sideways steps of a helical path: one per two steps."""
    return n_steps // 2


def seam_crossings(path: list[tuple[int, int]]) -> int:
    """How many times a path crosses the seam (protofilament 12 -> 0).

    Sideways steps advance one protofilament each, starting at
    protofilament 0; the seam is crossed on every 13th sideways step.
    """
    from .honeycomb import directions
    n_side = sum(1 for d in directions(path) if d == SIDEWAYS_DIRECTION)
    return n_side // PROTOFILAMENTS


def effective_turns(path: list[tuple[int, int]]) -> int:
    """Turn count including seam crossings: geometric turns plus one
    extra turn factor per seam crossing."""
    return turn_count(path) + seam_crossings(path)


def microtubule_transmission(path: list[tuple[int, int]], height: float,
                             width: int, rng=None) -> float:
    """Transmission of a path on the cylinder: the per-link law with
    the path's effective turns (geometric turns + seam crossings)."""
    return transmission(path, height, width, rng=rng,
                        extra_turns=seam_crossings(path))


def describe_mapping() -> dict:
    """The mapping's facts, in one place, for the report."""
    return {
        "protofilaments": PROTOFILAMENTS,
        "dimer_nm": DIMER_NM,
        "axial_steps_6": 6,
        "axial_advance_nm_6": axial_advance_nm(6),
        "helical_advance_nm_6": helical_advance_nm(6),
        "helical_sideways_6": sideways_steps(6),
        "helical_wrap_fraction_6": sideways_steps(6) / PROTOFILAMENTS,
        "seam_crossings_6": seam_crossings(helical_path(6)),
        "full_wrap_steps": 2 * PROTOFILAMENTS,
        "full_wrap_advance_nm": helical_advance_nm(2 * PROTOFILAMENTS),
        "seam_crossings_full_wrap": seam_crossings(helical_path(2 * PROTOFILAMENTS)),
    }
