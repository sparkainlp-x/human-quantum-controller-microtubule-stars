# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""The measure/act loop: a human controller on a wave state.

CLASSICAL toy, stdlib only. Each step (one measurement) the
controller measures the visibility V of a two-path superposition
under phase noise and a slow stellar-style drive, and may act.
The rule is the frozen one from human.py: act when V falls below
V_THRESH, applying at the NEXT step a phase correction to the
other path equal to KAPPA times the previous step's measured
relative-phase error (deviation from the design relative phase).
The correction is lag-1 by construction: it acts on the last
measurement, and the world has moved on. It corrects the
deviation from the DESIGN relative phase, not the design phase
itself.

The gain is a parameter (kappa, default KAPPA = 0.8, the v0.1.0
value): run_loop(..., kappa) runs the same lagged loop with a
different gain, and kappa = 0 is a wiring check (the correction
is identically zero, so ON must equal OFF exactly).

The no-lag variant lives in run_loop_nolag, a clearly separate
code path: at each step it measures the CURRENT step's raw
visibility first, decides from that measurement, and applies
the correction to the CURRENT step's phases before reporting
the step's visibility. It uses the same disturbance draws in
the same order as the lagged loop, so the two variants face
identical noise and drive step by step and only the timing of
the correction differs. With control off, both loops return
identical visibility lists.

Why lag-1 matters, stated before measuring: the drive is slow
(period 500 steps), so a lag-1 correction tracks it; the phase
noise is fresh every step, so a lag-1 correction cannot track it
— and the threshold gating means the controller acts only on the
low-V tail, which on the honeycomb is the negative-error tail
(V rises with the error near the design phase). That selective
action is the mechanism behind claim (3)'s corrected ceiling.

The step random draws use random.Random(seed * 1000 + 7), a
fixed formula documented here, so every run is reproducible from
its seed. The base amplitudes use one random.Random(seed) shared
across the paths in order, exactly as in the bee package.
"""

from __future__ import annotations

import cmath
import math
import random

from . import stars as st
from . import superposition as sp
from .human import KAPPA, RECALL_V, V_THRESH, correction, decide, wrap_phase

# --- The loop's fixed settings (frozen before measuring) ---
HEIGHT = 0.5       # barrier height, as in the bee package
WIDTH = 6          # barrier width in links, as in the bee package
TAU = 0.8          # turn-cost factor, as in the bee package
STEPS = 400        # steps per run; one step is one measurement
SIGMA_HEADLINE = 0.1   # headline phase-noise level
EPSILONS = (0.0, 0.2, 0.4, 0.6)  # stellar-drive strengths
NULL_PATHS = 100   # paths in the scrambled-phase null ensemble
NULL_DRAWS = 200   # draws per seed in the null (mean over steps uses STEPS)


def base_amplitudes(paths, seed: int, lattice=None, tau: float = TAU):
    """Base amplitudes of a pair, one rng per seed shared in order."""
    rng = random.Random(seed)
    result = sp.superpose(paths, HEIGHT, WIDTH, rng=rng,
                          lattice=lattice, tau=tau)
    return result["amplitudes"]


def design_visibility(paths, lattice=None, tau: float = TAU) -> float:
    """No-disorder visibility of a pair: the undisturbed value."""
    result = sp.superpose(paths, HEIGHT, WIDTH, rng=None,
                          lattice=lattice, tau=tau)
    return result["visibility"]


def run_loop(paths, seed: int, sigma: float, epsilon: float,
             control: bool, lattice=None, steps: int = STEPS,
             tau: float = TAU, kappa: float = KAPPA,
             lag: bool = True, modes=None) -> dict:
    """One run of the measure/act loop. Returns mean V, dwell, actions.

    paths: [first path, other path] (axial + helical on the
    honeycomb; straight + 1-turn on the square). The drive and the
    correction both act on the other path's phase. The design
    relative phase is the no-disorder phase difference.

    kappa: correction gain (default KAPPA = 0.8, the v0.1.0 value).
    lag: True runs the lag-1 loop below; False dispatches to the
    separate within-step loop run_loop_nolag (same disturbances,
    correction applied in the step it is measured).
    modes: drive modes passed to stars.drive_phase; None means the
    default slow mode (period 500). A single-mode set from
    stars.modes_for_period changes only the drive frequency, not
    its amplitude, so a period sweep tests tracking speed alone.
    """
    if not lag:
        return run_loop_nolag(paths, seed, sigma, epsilon, control,
                              lattice=lattice, steps=steps, tau=tau,
                              kappa=kappa, modes=modes)
    amps = base_amplitudes(paths, seed, lattice=lattice, tau=tau)
    a1, a2 = amps[0], amps[1]
    m1, m2 = abs(a1), abs(a2)
    ph1_0 = math.atan2(a1.imag, a1.real)
    ph2_0 = math.atan2(a2.imag, a2.real)
    design_dphi = ph2_0 - ph1_0
    if modes is None:
        modes = st.DEFAULT_MODES
    rng = random.Random(seed * 1000 + 7)
    corr = 0.0
    vs: list[float] = []
    intensities: list[float] = []
    actions = 0
    for t in range(steps):
        n1 = rng.gauss(0.0, sigma)
        n2 = rng.gauss(0.0, sigma)
        drive = st.drive_phase(t, epsilon, modes)
        raw1 = ph1_0 + n1
        raw2 = ph2_0 + n2 + drive
        ph1 = raw1
        ph2 = raw2 - corr
        amp1 = m1 * cmath.exp(1j * ph1)
        amp2 = m2 * cmath.exp(1j * ph2)
        total = amp1 + amp2
        v = abs(total) / (m1 + m2)
        vs.append(v)
        intensities.append(abs(total) ** 2)
        if control:
            err = wrap_phase((raw2 - raw1) - design_dphi)
            if decide(v):
                corr = correction(err, kappa)
                actions += 1
            else:
                corr = 0.0
    mean_v = sum(vs) / len(vs)
    dwell = sum(1 for v in vs if v >= RECALL_V) / len(vs)
    return {
        "mean_v": mean_v,
        "dwell": dwell,
        "actions": actions,
        "steps": steps,
        "vs": vs,
        "mean_intensity": sum(intensities) / len(intensities),
        "design_v": design_visibility(paths, lattice=lattice, tau=tau),
    }


def run_loop_nolag(paths, seed: int, sigma: float, epsilon: float,
                   control: bool, lattice=None, steps: int = STEPS,
                   tau: float = TAU, kappa: float = KAPPA,
                   modes=None) -> dict:
    """One run of the WITHIN-STEP (no-lag) measure/act loop.

    A clearly separate code path from run_loop, not a flag flip
    inside it. At each step the controller first measures the raw
    visibility of the CURRENT step (no correction applied yet),
    decides from that measurement, and then applies the correction
    to the CURRENT step's phases and reports the corrected
    visibility for the step. The correction removes kappa of the
    current step's measured relative-phase error, so it can never
    push the phase past the design phase: the residual error keeps
    the sign of the measured error, and the corrected visibility
    sits between the raw visibility and the design visibility
    (while the error stays inside the monotonic region around the
    design phase, which the headline noise and drive satisfy).

    The disturbance draws use the same formula and order as the
    lagged loop (one rng, seed * 1000 + 7, n1 then n2 each step),
    so the two variants face identical disturbances step by step;
    only the timing of the correction differs. With control off,
    both loops return identical visibility lists.
    """
    amps = base_amplitudes(paths, seed, lattice=lattice, tau=tau)
    a1, a2 = amps[0], amps[1]
    m1, m2 = abs(a1), abs(a2)
    ph1_0 = math.atan2(a1.imag, a1.real)
    ph2_0 = math.atan2(a2.imag, a2.real)
    design_dphi = ph2_0 - ph1_0
    if modes is None:
        modes = st.DEFAULT_MODES
    rng = random.Random(seed * 1000 + 7)
    vs: list[float] = []
    intensities: list[float] = []
    actions = 0
    for t in range(steps):
        n1 = rng.gauss(0.0, sigma)
        n2 = rng.gauss(0.0, sigma)
        drive = st.drive_phase(t, epsilon, modes)
        raw1 = ph1_0 + n1
        raw2 = ph2_0 + n2 + drive
        raw_dphi = raw2 - raw1
        v_pre = abs(m1 * cmath.exp(1j * raw1)
                    + m2 * cmath.exp(1j * raw2)) / (m1 + m2)
        corr = 0.0
        if control:
            err = wrap_phase(raw_dphi - design_dphi)
            if decide(v_pre):
                corr = correction(err, kappa)
                actions += 1
        amp1 = m1 * cmath.exp(1j * raw1)
        amp2 = m2 * cmath.exp(1j * (raw2 - corr))
        total = amp1 + amp2
        v = abs(total) / (m1 + m2)
        vs.append(v)
        intensities.append(abs(total) ** 2)
    mean_v = sum(vs) / len(vs)
    dwell = sum(1 for v in vs if v >= RECALL_V) / len(vs)
    return {
        "mean_v": mean_v,
        "dwell": dwell,
        "actions": actions,
        "steps": steps,
        "vs": vs,
        "mean_intensity": sum(intensities) / len(intensities),
        "design_v": design_visibility(paths, lattice=lattice, tau=tau),
    }


def run_null(seed: int, sigma: float = SIGMA_HEADLINE,
             epsilon: float = 0.3, steps: int = STEPS) -> dict:
    """Scrambled-phase null, controller ON: mean V must stay near 0.

    100 equal paths, uniform random phases re-drawn every step.
    The controller measures the ensemble V and, when it falls
    below threshold, applies its correction to one designated
    path (path 0) at the next step, rotating it toward path 1's
    phase by KAPPA of their measured difference. Because the
    phases are re-drawn every step, the correction is uncorrelated
    with the current error, so it cannot create visibility.
    """
    rng = random.Random(seed * 1000 + 7)
    corr = 0.0
    vs: list[float] = []
    for _ in range(steps):
        phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(NULL_PATHS)]
        phases[0] = (phases[0] - corr) % (2.0 * math.pi)
        amps = [cmath.exp(1j * p) for p in phases]
        v = abs(sum(amps)) / float(NULL_PATHS)
        vs.append(v)
        if decide(v):
            err = wrap_phase(phases[0] - phases[1])
            corr = correction(err)
        else:
            corr = 0.0
    return {"mean_v": sum(vs) / len(vs), "steps": steps, "vs": vs}


def deterministic_correction_case(disturbance: float = -0.5,
                                  kappa: float = KAPPA) -> dict:
    """Phase correction of a deterministic disturbance, at any gain.

    Honeycomb axial + helical pair, disturbed by `disturbance`
    radians on the other path's phase, no disorder. Returns V_raw
    and V after a correction that removes kappa of the
    disturbance. At kappa = 1.0 the correction removes the whole
    disturbance and V_corrected equals the design V exactly; at
    kappa = 0.8 it reproduces the v0.1.0 deterministic case
    (V = 0.8528); at kappa = 0.5 the residual error is half the
    disturbance. Hand-checkable: V = |m1 + m2 * exp(i * dphi)| /
    (m1 + m2) with m1 = 0.125, m2 = 0.125 * 0.8**2.5, design
    dphi = -pi/3.
    """
    from . import honeycomb as hc
    from . import microtubule as mt

    ax = mt.axial_path(6)
    he = mt.helical_path(6)
    result = sp.superpose([ax, he], HEIGHT, WIDTH, rng=None, lattice=hc)
    a1, a2 = result["amplitudes"]
    m1, m2 = abs(a1), abs(a2)
    design_dphi = math.atan2(a2.imag, a2.real) - math.atan2(a1.imag, a1.real)

    def vis(dphi: float) -> float:
        return abs(m1 + m2 * cmath.exp(1j * dphi)) / (m1 + m2)

    v_raw = vis(design_dphi + disturbance)
    v_corrected = vis(design_dphi + (1.0 - kappa) * disturbance)
    return {
        "disturbance": disturbance,
        "kappa": kappa,
        "design_dphi": design_dphi,
        "design_v": vis(design_dphi),
        "v_raw": v_raw,
        "v_corrected": v_corrected,
    }


def deterministic_mirror_case(disturbance: float = -0.5) -> dict:
    """Mirror vs phase correction on a deterministic case, no disorder.

    Honeycomb axial + helical pair, disturbed by `disturbance`
    radians on the other path's phase. Returns V_raw, V after the
    mirror (magnitude swap: V unchanged), and V after the phase
    correction (KAPPA of the disturbance removed), plus D and C.
    """
    from . import honeycomb as hc
    from . import microtubule as mt

    ax = mt.axial_path(6)
    he = mt.helical_path(6)
    result = sp.superpose([ax, he], HEIGHT, WIDTH, rng=None, lattice=hc)
    a1, a2 = result["amplitudes"]
    m1, m2 = abs(a1), abs(a2)
    design_dphi = math.atan2(a2.imag, a2.real) - math.atan2(a1.imag, a1.real)
    raw_dphi = design_dphi + disturbance

    def vis(dphi: float, first: float = m1, other: float = m2) -> float:
        return abs(first + other * cmath.exp(1j * dphi)) / (first + other)

    v_raw = vis(raw_dphi)
    v_mirror = vis(raw_dphi, first=m2, other=m1)
    # The correction removes KAPPA of the disturbance, toward design:
    v_corrected = vis(design_dphi + (1.0 - KAPPA) * disturbance)
    d = m1 * m1 / (m1 * m1 + m2 * m2)
    c = m2 * m2 / (m1 * m1 + m2 * m2)
    return {
        "disturbance": disturbance,
        "design_dphi": design_dphi,
        "design_v": vis(design_dphi),
        "v_raw": v_raw,
        "v_mirror": v_mirror,
        "v_corrected": v_corrected,
        "d": d,
        "c": c,
    }
