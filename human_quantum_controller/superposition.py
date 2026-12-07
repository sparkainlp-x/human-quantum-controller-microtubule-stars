# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Copied unchanged from bee-superposition-microtubule v0.1.2 (superposition.py).
"""Wave-function superposition on the honeycomb: the model.

CLASSICAL wave toy, stdlib only. The complex amplitudes here are a
model, not quantum mechanics: no real quantum measurement is claimed,
and nothing here says anything about consciousness or about coherence
in a living brain.

The per-link law is reused exactly from bee-geometry-tunneling
v0.1.0 (which reused it from the earlier membrane work): each barrier
link contributes one factor (1 - h), a 60-degree turn costs a factor
tau = 0.8, and a small per-link disorder multiplies each link by
(1 + eps), eps ~ N(0, 0.05), drawn per frozen seed. Since v0.1.2 tau
is a parameter of transmission/amplitude/superpose (default 0.8, so
every earlier call reproduces its old result exactly); the v0.1.2
tau sweep (tau in {0.6, 0.8, 0.95} on both lattices) separates the
two jobs of a turn -- cutting transmission (magnitude, set by tau)
from rotating the phase (set by the turn angle). Transmission of
a path (a probability, 0 <= T <= 1):

    T = tau^m * (1 - h)^w * prod(1 + eps_i),

clamped to [0, 1], where w is the number of barrier links and m the
turn count. At h = 0 the barrier is a no-op (T = tau^m); at h = 1
the chain is cut (T = 0). Disorder draws use stdlib random.Random,
so the draws differ from the earlier package's draws; the law
is the same, the jitter realisations are not.

Superposition: a path contributes one complex amplitude

    A = sqrt(T) * exp(i * phi),   phi = m * PHASE_PER_TURN,

where m is the path's turn count (extra turns, e.g. a microtubule
seam crossing, add to m) and PHASE_PER_TURN = pi/3 is a DESIGNED
rule, stated as such: each 60-degree turn rotates the wave's
direction by 60 degrees, and the geometric phase assigned is the
turn angle itself. It is a design choice of this toy, not a measured
physical constant -- exactly as tau = 0.8 is a designed parameter.
On the square lattice (v0.1.1, square.py) the same rule gives
PHASE_PER_TURN = pi/2 per 90-degree turn: the phase rule is "the
turn angle itself", so it moves with the lattice angle. That move
is the discriminating test of v0.1.1.

Interference visibility of a set of amplitudes (defined once, used
everywhere):

    V = |sum(A_j)| / sum(|A_j|),   0 <= V <= 1.

V = 1 when all paths are in phase; V = 0 when they cancel exactly.
For two equal-magnitude paths with phase difference dphi,
V = |cos(dphi / 2)|. Because phi = m * pi/3, V is periodic in the
turn-count difference: it falls as the difference grows from 0 to
3 turns (phase difference 0 to pi), then rises again as the phase
wraps past pi. That wrap is a measured property of this toy, not a
failure of the arithmetic -- see lab claim (3).

Phase noise (decoherence in the toy): each link of a path adds an
independent Gaussian phase jitter delta ~ N(0, sigma); a path's
total phase jitter is the sum over its links. Noise is applied to
the phase only, never to the magnitude. sigma is in radians.
"""

from __future__ import annotations

import cmath
import math
import random

from . import honeycomb as hc

# --- Designed constants (fixed before measuring) ---
TAU_TURN = 0.8          # transmission factor per 60-degree turn
DISORDER_SIGMA = 0.05   # per-link coupling disorder (sd)
PHASE_PER_TURN = hc.PHASE_PER_TURN  # geometric phase per honeycomb turn (designed)


def transmission(path: list[tuple[int, int]], height: float,
                 width: int, rng: random.Random | None = None,
                 extra_turns: int = 0, lattice=None,
                 tau: float = TAU_TURN) -> float:
    """Tunneling probability of a path through a barrier of `width` links
    at height `height`. See module docstring for the rule. `rng` is a
    stdlib random.Random (None = no disorder, eps = 0). `extra_turns`
    adds turn factors, e.g. for a microtubule seam crossing.
    `lattice` is the lattice module the path lives on (honeycomb by
    default; square for the v0.1.1 geometry test): it supplies
    `turn_count` and `barrier_links`. The law itself is the same on
    every lattice -- only the turn count differs. `tau` is the
    transmission factor per turn (v0.1.2: a parameter, defaulting to
    TAU_TURN = 0.8, so every earlier call reproduces its old result
    exactly). tau must be in (0, 1]."""
    if lattice is None:
        lattice = hc
    if not 0.0 <= height <= 1.0:
        raise ValueError("height must be in [0, 1]")
    if extra_turns < 0:
        raise ValueError("extra_turns must be >= 0")
    if not 0.0 < tau <= 1.0:
        raise ValueError("tau must be in (0, 1]")
    links = lattice.barrier_links(path, width)
    m = lattice.turn_count(path) + extra_turns
    t = float(tau) ** m
    for _ in links:
        eps = float(rng.gauss(0.0, DISORDER_SIGMA)) if rng is not None else 0.0
        t *= (1.0 - height) * (1.0 + eps)
    return float(min(max(t, 0.0), 1.0))


def geometric_phase(path: list[tuple[int, int]], extra_turns: int = 0,
                    lattice=None) -> float:
    """Geometric phase of a path: turn count times the lattice's
    PHASE_PER_TURN (pi/3 on the honeycomb, pi/2 on the square)."""
    if lattice is None:
        lattice = hc
    return (lattice.turn_count(path) + extra_turns) * lattice.PHASE_PER_TURN


def amplitude(path: list[tuple[int, int]], height: float, width: int,
              rng: random.Random | None = None,
              extra_turns: int = 0, lattice=None,
              tau: float = TAU_TURN) -> complex:
    """Complex amplitude of a path: sqrt(T) * exp(i * phi). `tau` is
    the transmission factor per turn (v0.1.2 parameter, default 0.8)."""
    t = transmission(path, height, width, rng=rng, extra_turns=extra_turns,
                     lattice=lattice, tau=tau)
    phi = geometric_phase(path, extra_turns=extra_turns, lattice=lattice)
    return math.sqrt(t) * cmath.exp(1j * phi)


def visibility(amplitudes: list[complex]) -> float:
    """Interference visibility V = |sum(A)| / sum(|A|). 0 <= V <= 1.

    V = 1 when all amplitudes are in phase; V = 0 on exact
    cancellation. Empty input raises; all-zero amplitudes give 0.
    """
    if not amplitudes:
        raise ValueError("visibility needs at least one amplitude")
    denom = sum(abs(a) for a in amplitudes)
    if denom == 0.0:
        return 0.0
    return float(abs(sum(amplitudes)) / denom)


def superpose(paths: list[list[tuple[int, int]]], height: float,
              width: int, rng: random.Random | None = None,
              extra_turns: list[int] | None = None,
              lattice=None, tau: float = TAU_TURN) -> dict:
    """Superpose a list of paths: their complex amplitudes, the total
    amplitude, the total transmitted intensity |sum(A)|^2, and V.

    One rng is shared across the paths in order, so a seeded run is
    reproducible. `extra_turns` is a per-path list (default all 0).
    `lattice` is the lattice module the paths live on (honeycomb by
    default; square for the v0.1.1 geometry test). `tau` is the
    transmission factor per turn (v0.1.2 parameter, default 0.8).
    """
    if extra_turns is None:
        extra_turns = [0] * len(paths)
    if len(extra_turns) != len(paths):
        raise ValueError("extra_turns must match the number of paths")
    amps = [amplitude(p, height, width, rng=rng, extra_turns=e,
                      lattice=lattice, tau=tau)
            for p, e in zip(paths, extra_turns)]
    total = sum(amps)
    return {"amplitudes": amps, "total": total,
            "intensity": abs(total) ** 2,
            "incoherent_intensity": sum(abs(a) ** 2 for a in amps),
            "visibility": visibility(amps)}


def noisy_visibility(amplitudes: list[complex], sigma: float,
                     rng: random.Random) -> float:
    """Visibility after adding independent Gaussian phase noise to each
    amplitude: each path's phase is shifted by a draw ~ N(0, sigma).
    Magnitudes are untouched. sigma is in radians."""
    if sigma < 0:
        raise ValueError("sigma must be >= 0")
    noisy = [abs(a) * cmath.exp(1j * (cmath.phase(a) + rng.gauss(0.0, sigma)))
             for a in amplitudes]
    return visibility(noisy)


def parallel_total(n_paths: int, single_amplitude: complex) -> dict:
    """Coherent sum of `n_paths` identical in-phase amplitudes.

    Total amplitude grows linearly with n_paths; total intensity
    |sum|^2 grows as n_paths^2, against n_paths * |A|^2 for the
    incoherent sum. Visibility stays 1.
    """
    if n_paths < 0:
        raise ValueError("n_paths must be >= 0")
    amps = [single_amplitude] * n_paths
    total = sum(amps)
    return {"n_paths": n_paths, "total_amplitude": total,
            "total_intensity": abs(total) ** 2,
            "incoherent_intensity": n_paths * abs(single_amplitude) ** 2,
            "visibility": visibility(amps) if amps else 0.0}
