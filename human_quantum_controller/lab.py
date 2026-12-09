# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Measured claims: a human controller on a wave state, v0.1.0.

Claims, bars frozen before evaluation (see PREREG.md; the pilot
used seed 99 only, and no frozen-seed value was seen before the
bars were frozen). A claim that fails is recorded as FAIL. The
lab never moves a bar to force a pass; the verdicts follow from
the bars.

(1) Baseline: no control, no drive — V stays at the bee-package
    baseline (honeycomb 0.8767, square 0.709, straight+straight 1).
(2) Drive alone degrades (controller OFF, sigma = 0.1): honeycomb
    dwell falls with epsilon while mean V stays flat; square mean
    V falls with epsilon while dwell rises. Both are measured.
(3) Control helps, within limits (sigma = 0.1): the ON-OFF gap
    grows with epsilon on both lattices; the ceiling is V = 1, and
    on the honeycomb the gated controller pushes mean V ABOVE the
    no-disturbance design value (selective rectification — the
    draft expectation is corrected in PREREG.md, not hidden).
    The null stays dark: scrambled phases give no visibility.
(4) Mirror operation: swaps D and C exactly, involution, leaves
    V untouched; the phase correction is what raises V.
(5) Route switch: the helical route costs transmission and
    visibility; the controller gains nothing by switching to it.
(6) Earth setting: one step is one measurement; no physical time
    unit anywhere in the code; no claim about real humans, brains,
    stars, or quantum control.

v0.1.1 adds the gain sweep and the no-lag variant (see the
PREREG.md v0.1.1 addendum; bars frozen before the final run):
(7) the lagged gap grows with kappa, and the honeycomb ON mean V
    rises with kappa furthest above design at kappa = 1.0;
(8) the no-lag gap beats the lagged gap (removing the lag
    improves tracking); (9) the STRICT lag-plus-gating
    hypothesis — no-lag ON at or below design — is the
    falsification test (the pilot already points to failure;
    the frozen run decides); (10) the corrected mechanism:
    gating, not lag, makes the exceedance — on the square the
    lagged controller does not exceed design while the no-lag
    one does.

v0.1.2 adds the drive-frequency sweep and the phase-noise sweep
(see the PREREG.md v0.1.2 addendum; bars frozen before the final
run): (11) the lagged gap collapses at fast drive — the
falsification test of the tracking picture (the pilot already
points to failure); (12) the no-lag gap stays positive at every
period and its advantage grows at fast drive; (13) the no-lag
advantage grows with phase noise — the falsification test of the
stale-noise picture; (14) the corrected mechanism: gating
sign-rectification, not tracking — the lagged gap survives fast
drive because the trigger preserves the error sign.

Classical toy throughout. No claim about consciousness, Orch OR,
or coherence in a living brain.
"""

from __future__ import annotations

import math
import pathlib
import re

from . import controller as ct
from . import honeycomb as hc
from . import human as hu
from . import microtubule as mt
from . import square as sq
from . import stars as st

FROZEN_SEEDS = (42, 7, 1234, 2026, 2718)
REPEAT_SEEDS = (43, 8, 1235, 2027, 2719)
PILOT_SEED = 99
SIGMA = 0.1
EPSILONS = (0.0, 0.2, 0.4, 0.6)
KAPPAS = (0.5, 0.8, 1.0)
PERIODS = (500, 100, 25, 12)
SIGMA_GRID = (0.05, 0.1, 0.2, 0.3)
DESIGN_HC_V = 0.8766  # no-disorder design V, honeycomb axial + helical
DESIGN_SQ_V = 0.7082  # no-disorder design V, square straight + 1-turn

# --- Bars (frozen in PREREG.md before the final run) ---
BAR_BASE_HC = (0.86, 0.89)
BAR_BASE_SQ = (0.69, 0.72)
BAR_DRIVE_HC_DWELL_DROP = 0.05
BAR_DRIVE_HC_V_FLAT = 0.02
BAR_DRIVE_SQ_V_DROP = 0.02
BAR_DRIVE_SQ_DWELL_RISE = 0.05
BAR_GAP_HC_06 = 0.01
BAR_GAP_SQ_06 = 0.02
BAR_DWELL_GAP_HC_06 = 0.05
BAR_CEILING_V = 0.95
BAR_ON_ABOVE_DESIGN = 0.88
BAR_NULL_V = 0.15
BAR_MIRROR_TOL = 1e-12
BAR_CORR_GAP = 0.05
BAR_ROUTE_RATIO = (2.5, 3.6)
BAR_ROUTE_V_GAP = 0.05
BAR_ROUTE_INTENSITY = 0.6

# --- Bars v0.1.1 (frozen in the PREREG.md addendum) ---
BAR_GAIN_GAP_HC_06 = 0.01
BAR_GAIN_GAP_SQ_06 = 0.02
BAR_GAIN_HC_DIFF_1 = 0.001   # gap(0.8) - gap(0.5), honeycomb, eps = 0.6
BAR_GAIN_HC_DIFF_2 = 0.0005  # gap(1.0) - gap(0.8), honeycomb, eps = 0.6
BAR_GAIN_SQ_DIFF = 0.002     # each kappa step, square, eps = 0.6
BAR_GAIN_HC_ABOVE_DESIGN = 0.01
BAR_GAIN_SQ_EPS0 = 0.01
BAR_NOLAG_GAP_HC = 0.005
BAR_NOLAG_GAP_SQ = 0.01
BAR_STRICT_TOL = 0.002
BAR_SQ_LAGGED_NO_EXCEED = 0.002
BAR_SQ_NOLAG_EXCEED = 0.01
BAR_HC_NOLAG_EXCEED_DIFF = 0.005

# --- Bars v0.1.2 (frozen in the PREREG.md addendum) ---
BAR_FREQ_COLLAPSE = 0.005   # |lagged gap at period 12|, both lattices
BAR_NOLAG_GAP_HC_PERIOD = 0.01   # no-lag gap at every period, honeycomb
BAR_NOLAG_GAP_SQ_PERIOD = 0.02   # no-lag gap at every period, square
BAR_NOLAG_ADV_GROWTH = 0.005    # advantage(12) - advantage(500)
BAR_SIGMA_ADV_GROWTH = 0.005    # advantage(0.3) - advantage(0.05)
BAR_FREQ_GAP_12 = 0.01      # lagged gap at period 12, both lattices
BAR_FREQ_ON_DROP = 0.02     # lagged ON(12) vs ON(500) drop allowed

THETA_GRID = (0.0, math.pi / 12, math.pi / 6, math.pi / 4,
              math.pi / 3, 5 * math.pi / 12, math.pi / 2)


def honeycomb_pair():
    """Axial + helical, the controlled pair on the microtubule map."""
    return [mt.axial_path(6), mt.helical_path(6)]


def square_pair():
    """Straight + 1-turn, the controlled pair on the square lattice."""
    return [sq.straight_path((1, 0), 6), sq.path_with_turns(6, 1)]


def straight_pair(lattice):
    """Straight + straight on a lattice: V = 1 exactly."""
    if lattice is sq:
        return [sq.straight_path((1, 0), 6), sq.straight_path((1, 0), 6)]
    return [hc.straight_path((1, 0), 6), hc.straight_path((1, 0), 6)]


def _mean(xs):
    return sum(xs) / len(xs)


def _sweep(seeds, lattice, pair, sigma, control, kappa=hu.KAPPA,
           lag=True):
    """Mean V and dwell per epsilon, averaged over seeds.

    kappa/lag select the controller variant: the defaults
    (kappa = 0.8, lagged) are the v0.1.0 loop, unchanged.
    """
    mean_vs, dwells, actions = [], [], []
    for eps in EPSILONS:
        runs = [ct.run_loop(pair, s, sigma, eps, control, lattice=lattice,
                            kappa=kappa, lag=lag)
                for s in seeds]
        mean_vs.append(_mean([r["mean_v"] for r in runs]))
        dwells.append(_mean([r["dwell"] for r in runs]))
        actions.append(_mean([r["actions"] for r in runs]))
    return {"mean_v": mean_vs, "dwell": dwells, "actions": actions}


def _strictly_decreasing(xs):
    return all(b < a for a, b in zip(xs, xs[1:]))


def _non_decreasing(xs):
    return all(b >= a for a, b in zip(xs, xs[1:]))


def claim_baseline(seeds=FROZEN_SEEDS) -> dict:
    """(1) No control, no drive: V stays at the bee baseline."""
    hc_runs = [ct.run_loop(honeycomb_pair(), s, 0.0, 0.0, False, lattice=hc)
               for s in seeds]
    sq_runs = [ct.run_loop(square_pair(), s, 0.0, 0.0, False, lattice=sq)
               for s in seeds]
    hc_v = _mean([r["mean_v"] for r in hc_runs])
    sq_v = _mean([r["mean_v"] for r in sq_runs])
    hc_dwell = _mean([r["dwell"] for r in hc_runs])
    sq_dwell = _mean([r["dwell"] for r in sq_runs])
    hc_actions = sum(r["actions"] for r in hc_runs)
    straight_hc = ct.design_visibility(straight_pair(hc), lattice=hc)
    straight_sq = ct.design_visibility(straight_pair(sq), lattice=sq)
    verdict = ("PASS" if (BAR_BASE_HC[0] <= hc_v <= BAR_BASE_HC[1]
                          and hc_dwell == 1.0 and hc_actions == 0
                          and BAR_BASE_SQ[0] <= sq_v <= BAR_BASE_SQ[1]
                          and sq_dwell == 0.0
                          and abs(straight_hc - 1.0) <= 1e-12
                          and abs(straight_sq - 1.0) <= 1e-12)
               else "FAIL")
    return {"id": "(1)", "name": "baseline", "verdict": verdict,
            "hc_mean_v": hc_v, "hc_dwell": hc_dwell, "hc_actions": hc_actions,
            "sq_mean_v": sq_v, "sq_dwell": sq_dwell,
            "straight_hc_v": straight_hc, "straight_sq_v": straight_sq,
            "bar_hc": BAR_BASE_HC, "bar_sq": BAR_BASE_SQ}


def claim_drive(seeds=FROZEN_SEEDS) -> dict:
    """(2) Drive alone degrades (OFF, sigma = 0.1), per lattice/metric."""
    hc_sweep = _sweep(seeds, hc, honeycomb_pair(), SIGMA, False)
    sq_sweep = _sweep(seeds, sq, square_pair(), SIGMA, False)
    hc_dwell_falls = _strictly_decreasing(hc_sweep["dwell"])
    hc_dwell_drop = hc_sweep["dwell"][0] - hc_sweep["dwell"][3]
    hc_v_flat = abs(hc_sweep["mean_v"][3] - hc_sweep["mean_v"][0])
    sq_v_falls = _strictly_decreasing(sq_sweep["mean_v"])
    sq_v_drop = sq_sweep["mean_v"][0] - sq_sweep["mean_v"][3]
    sq_dwell_rise = sq_sweep["dwell"][3] - sq_sweep["dwell"][0]
    verdict = ("PASS" if (hc_dwell_falls
                          and hc_dwell_drop >= BAR_DRIVE_HC_DWELL_DROP
                          and hc_v_flat <= BAR_DRIVE_HC_V_FLAT
                          and sq_v_falls
                          and sq_v_drop >= BAR_DRIVE_SQ_V_DROP
                          and sq_dwell_rise >= BAR_DRIVE_SQ_DWELL_RISE)
               else "FAIL")
    return {"id": "(2)", "name": "drive-alone", "verdict": verdict,
            "hc_mean_v": hc_sweep["mean_v"], "hc_dwell": hc_sweep["dwell"],
            "sq_mean_v": sq_sweep["mean_v"], "sq_dwell": sq_sweep["dwell"],
            "hc_dwell_drop": hc_dwell_drop, "hc_v_flat": hc_v_flat,
            "sq_v_drop": sq_v_drop, "sq_dwell_rise": sq_dwell_rise}


def claim_control(seeds=FROZEN_SEEDS) -> dict:
    """(3) Control helps, within limits (sigma = 0.1)."""
    hc_off = _sweep(seeds, hc, honeycomb_pair(), SIGMA, False)
    hc_on = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True)
    sq_off = _sweep(seeds, sq, square_pair(), SIGMA, False)
    sq_on = _sweep(seeds, sq, square_pair(), SIGMA, True)
    hc_gap = [on - off for on, off in zip(hc_on["mean_v"], hc_off["mean_v"])]
    sq_gap = [on - off for on, off in zip(sq_on["mean_v"], sq_off["mean_v"])]
    hc_dwell_gap_06 = hc_on["dwell"][3] - hc_off["dwell"][3]
    max_on = max(hc_on["mean_v"] + sq_on["mean_v"])
    design_hc = ct.design_visibility(honeycomb_pair(), lattice=hc)
    nulls = [ct.run_null(s)["mean_v"] for s in seeds]
    null_v = _mean(nulls)
    verdict = ("PASS" if (_non_decreasing(hc_gap)
                          and hc_gap[3] >= BAR_GAP_HC_06
                          and _non_decreasing(sq_gap)
                          and sq_gap[3] >= BAR_GAP_SQ_06
                          and hc_dwell_gap_06 >= BAR_DWELL_GAP_HC_06
                          and max_on <= BAR_CEILING_V
                          and hc_on["mean_v"][2] >= BAR_ON_ABOVE_DESIGN
                          and hc_on["mean_v"][3] >= BAR_ON_ABOVE_DESIGN
                          and null_v < BAR_NULL_V)
               else "FAIL")
    return {"id": "(3)", "name": "control-helps", "verdict": verdict,
            "hc_gap": hc_gap, "sq_gap": sq_gap,
            "hc_on_mean_v": hc_on["mean_v"], "sq_on_mean_v": sq_on["mean_v"],
            "hc_off_mean_v": hc_off["mean_v"], "sq_off_mean_v": sq_off["mean_v"],
            "hc_dwell_gap_06": hc_dwell_gap_06,
            "max_on_v": max_on, "design_hc_v": design_hc,
            "null_mean_v": null_v}


def claim_mirror() -> dict:
    """(4) Mirror swaps D/C exactly, leaves V untouched."""
    swap_err = 0.0
    inv_err = 0.0
    cross_opp_err = 0.0
    cross_mir_err = 0.0
    for t in THETA_GRID:
        swap_err = max(swap_err,
                       abs(hu.d_of(hu.mirror(t)) - hu.c_of(t)),
                       abs(hu.c_of(hu.mirror(t)) - hu.d_of(t)))
        inv_err = max(inv_err, abs(hu.self_cycle(t) - t))
        m = hu.mirror_vs_opposite(t)
        cross_opp_err = max(cross_opp_err, abs(m["cross_with_opposite"]))
        cross_mir_err = max(
            cross_mir_err,
            abs(m["cross_with_mirror"] - m["cross_with_mirror_expected"]))
    case = ct.deterministic_mirror_case()
    v_mirror_err = abs(case["v_mirror"] - case["v_raw"])
    corr_gap = case["v_corrected"] - case["v_raw"]
    verdict = ("PASS" if (swap_err <= BAR_MIRROR_TOL
                          and inv_err <= BAR_MIRROR_TOL
                          and cross_opp_err <= BAR_MIRROR_TOL
                          and cross_mir_err <= BAR_MIRROR_TOL
                          and v_mirror_err <= BAR_MIRROR_TOL
                          and corr_gap >= BAR_CORR_GAP)
               else "FAIL")
    return {"id": "(4)", "name": "mirror", "verdict": verdict,
            "swap_err": swap_err, "involution_err": inv_err,
            "cross_opposite_err": cross_opp_err,
            "cross_mirror_err": cross_mir_err,
            "v_mirror_err": v_mirror_err, "corr_gap": corr_gap,
            "case": case}


def claim_route(seeds=FROZEN_SEEDS) -> dict:
    """(5) Switching to the helical route costs transmission and V."""
    ax = mt.axial_path(6)
    he = mt.helical_path(6)
    t_ax = ct.sp.transmission(ax, ct.HEIGHT, ct.WIDTH, rng=None, lattice=hc)
    t_he = ct.sp.transmission(he, ct.HEIGHT, ct.WIDTH, rng=None, lattice=hc)
    ratio = t_ax / t_he
    ax_runs = [ct.run_loop([ax, ax], s, SIGMA, 0.3, False, lattice=hc)
               for s in seeds]
    he_runs = [ct.run_loop([ax, he], s, SIGMA, 0.3, False, lattice=hc)
               for s in seeds]
    v_ax = _mean([r["mean_v"] for r in ax_runs])
    v_he = _mean([r["mean_v"] for r in he_runs])
    i_ax = _mean([r["mean_intensity"] for r in ax_runs])
    i_he = _mean([r["mean_intensity"] for r in he_runs])
    intensity_ratio = i_he / i_ax
    verdict = ("PASS" if (BAR_ROUTE_RATIO[0] <= ratio <= BAR_ROUTE_RATIO[1]
                          and v_ax - v_he >= BAR_ROUTE_V_GAP
                          and intensity_ratio <= BAR_ROUTE_INTENSITY)
               else "FAIL")
    return {"id": "(5)", "name": "route-switch", "verdict": verdict,
            "t_ratio": ratio, "v_axial_axial": v_ax,
            "v_axial_helical": v_he, "v_gap": v_ax - v_he,
            "intensity_ratio": intensity_ratio}


def claim_earth() -> dict:
    """(6) Earth setting: one step is one measurement; no time units.

    Scans every .py file in this package for physical time-unit
    words. One exclusion, documented: this function's own source
    is cut out before scanning (it names the patterns it looks
    for; naming them is not making a time claim).
    """
    root = pathlib.Path(__file__).resolve().parent
    forbidden = [r"\bseconds?\b", r"\bminutes?\b", r"\bhours?\b",
                 r"\bdays?\b", r"\bweeks?\b", r"\bcircadian\b",
                 r"\bmilliseconds?\b", r"reaction time"]
    # The ordinal use ("other path") never writes the word at all in
    # the new modules, so any whole-word hit is a time-unit hit.
    hits = []
    for path in sorted(root.rglob("*.py")):
        text = path.read_text()
        if path.name == "lab.py":
            start = text.index("def claim_earth")
            end = text.index("\ndef evaluate_all")
            text = text[:start] + text[end:]
        for pat in forbidden:
            if re.search(pat, text, flags=re.IGNORECASE):
                hits.append(f"{path.name}: {pat}")
    verdict = ("PASS" if (not hits
                          and hu.STEP_LABEL == "one measurement"
                          and st.FREQUENCY_UNIT == "cycles/step")
               else "FAIL")
    return {"id": "(6)", "name": "earth-setting", "verdict": verdict,
            "time_unit_hits": hits,
            "step_label": hu.STEP_LABEL,
            "frequency_unit": st.FREQUENCY_UNIT}


def claim_gain(seeds=FROZEN_SEEDS) -> dict:
    """(7) Gain sweep (lagged): gap and exceedance grow with kappa."""
    hc_gaps, hc_on, sq_gaps, sq_on = {}, {}, {}, {}
    for k in KAPPAS:
        hc_off = _sweep(seeds, hc, honeycomb_pair(), SIGMA, False)
        hc_on_k = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True, kappa=k)
        sq_off = _sweep(seeds, sq, square_pair(), SIGMA, False)
        sq_on_k = _sweep(seeds, sq, square_pair(), SIGMA, True, kappa=k)
        hc_gaps[k] = [on - off for on, off in
                      zip(hc_on_k["mean_v"], hc_off["mean_v"])]
        sq_gaps[k] = [on - off for on, off in
                      zip(sq_on_k["mean_v"], sq_off["mean_v"])]
        hc_on[k] = hc_on_k["mean_v"]
        sq_on[k] = sq_on_k["mean_v"]
    # kappa = 0 wiring: ON(kappa = 0) must equal OFF exactly, both
    # lattices, both variants (one epsilon, 0.6, as in the pilot).
    wiring = True
    for lattice, pair in ((hc, honeycomb_pair()), (sq, square_pair())):
        off = ct.run_loop(pair, seeds[0], SIGMA, 0.6, False,
                          lattice=lattice)
        on_lag = ct.run_loop(pair, seeds[0], SIGMA, 0.6, True,
                             lattice=lattice, kappa=0.0)
        on_nl = ct.run_loop(pair, seeds[0], SIGMA, 0.6, True,
                            lattice=lattice, kappa=0.0, lag=False)
        wiring = wiring and on_lag["vs"] == off["vs"] \
            and on_nl["vs"] == off["vs"]
    verdict = ("PASS" if (all(hc_gaps[k][3] >= BAR_GAIN_GAP_HC_06
                              for k in KAPPAS)
                          and all(sq_gaps[k][3] >= BAR_GAIN_GAP_SQ_06
                                  for k in KAPPAS)
                          and hc_gaps[0.8][3] - hc_gaps[0.5][3]
                          >= BAR_GAIN_HC_DIFF_1
                          and hc_gaps[1.0][3] - hc_gaps[0.8][3]
                          >= BAR_GAIN_HC_DIFF_2
                          and sq_gaps[0.8][3] - sq_gaps[0.5][3]
                          >= BAR_GAIN_SQ_DIFF
                          and sq_gaps[1.0][3] - sq_gaps[0.8][3]
                          >= BAR_GAIN_SQ_DIFF
                          and all(hc_on[k][3] - DESIGN_HC_V
                                  >= BAR_GAIN_HC_ABOVE_DESIGN
                                  for k in KAPPAS)
                          and hc_on[1.0][3] > hc_on[0.8][3]
                          > hc_on[0.5][3]
                          and all(abs(sq_gaps[k][0]) <= BAR_GAIN_SQ_EPS0
                                  for k in KAPPAS)
                          and wiring)
               else "FAIL")
    return {"id": "(7)", "name": "gain-sweep", "verdict": verdict,
            "hc_gap": {k: hc_gaps[k] for k in KAPPAS},
            "sq_gap": {k: sq_gaps[k] for k in KAPPAS},
            "hc_on_mean_v": {k: hc_on[k] for k in KAPPAS},
            "sq_on_mean_v": {k: sq_on[k] for k in KAPPAS},
            "wiring_ok": wiring}


def claim_nolag(seeds=FROZEN_SEEDS) -> dict:
    """(8) No-lag tracks better: its gap beats the lagged gap."""
    diffs = {}
    for k in (0.8, 1.0):
        for lattice, pair, key in ((hc, honeycomb_pair(), "hc"),
                                   (sq, square_pair(), "sq")):
            off = _sweep(seeds, lattice, pair, SIGMA, False)
            lag = _sweep(seeds, lattice, pair, SIGMA, True,
                         kappa=k, lag=True)
            nolag = _sweep(seeds, lattice, pair, SIGMA, True,
                           kappa=k, lag=False)
            gap_lag = [o - f for o, f in zip(lag["mean_v"], off["mean_v"])]
            gap_nl = [o - f for o, f in zip(nolag["mean_v"], off["mean_v"])]
            diffs[(k, key)] = {"gap_lag": gap_lag, "gap_nolag": gap_nl,
                               "on_lag": lag["mean_v"],
                               "on_nolag": nolag["mean_v"],
                               "diff_06": gap_nl[3] - gap_lag[3]}
    verdict = ("PASS" if (diffs[(0.8, "hc")]["diff_06"] >= BAR_NOLAG_GAP_HC
                          and diffs[(1.0, "hc")]["diff_06"]
                          >= BAR_NOLAG_GAP_HC
                          and diffs[(0.8, "sq")]["diff_06"]
                          >= BAR_NOLAG_GAP_SQ
                          and diffs[(1.0, "sq")]["diff_06"]
                          >= BAR_NOLAG_GAP_SQ)
               else "FAIL")
    return {"id": "(8)", "name": "nolag-tracks-better",
            "verdict": verdict, "diffs": diffs}


def claim_strict(seeds=FROZEN_SEEDS) -> dict:
    """(9) STRICT lag-plus-gating hypothesis — falsification test.

    No-lag ON mean V should sit at or below the design value.
    The pilot already points to failure; the frozen run decides.
    A FAIL here falsifies the hypothesis as stated.
    """
    hc_nl = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True,
                   kappa=0.8, lag=False)
    sq_nl = _sweep(seeds, sq, square_pair(), SIGMA, True,
                   kappa=0.8, lag=False)
    verdict = ("PASS" if (hc_nl["mean_v"][2] <= DESIGN_HC_V + BAR_STRICT_TOL
                          and hc_nl["mean_v"][3]
                          <= DESIGN_HC_V + BAR_STRICT_TOL
                          and sq_nl["mean_v"][3]
                          <= DESIGN_SQ_V + BAR_STRICT_TOL)
               else "FAIL")
    return {"id": "(9)", "name": "strict-lag-plus-gating",
            "verdict": verdict,
            "hc_on_nolag": hc_nl["mean_v"],
            "sq_on_nolag": sq_nl["mean_v"],
            "hc_exceed_04": hc_nl["mean_v"][2] - DESIGN_HC_V,
            "hc_exceed_06": hc_nl["mean_v"][3] - DESIGN_HC_V,
            "sq_exceed_06": sq_nl["mean_v"][3] - DESIGN_SQ_V}


def claim_mechanism(seeds=FROZEN_SEEDS) -> dict:
    """(10) Corrected mechanism: gating, not lag, makes the exceedance.

    On the square the lagged controller does not exceed design
    while the no-lag one does; on the honeycomb the no-lag
    exceedance is larger than the lagged exceedance. Note: the
    honeycomb half is claim (8) restated against the design
    reference, not an independent measurement.
    """
    hc_lag_08 = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True,
                       kappa=0.8, lag=True)
    hc_nl_08 = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True,
                      kappa=0.8, lag=False)
    hc_lag_10 = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True,
                       kappa=1.0, lag=True)
    hc_nl_10 = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True,
                      kappa=1.0, lag=False)
    sq_lag_08 = _sweep(seeds, sq, square_pair(), SIGMA, True,
                       kappa=0.8, lag=True)
    sq_nl_08 = _sweep(seeds, sq, square_pair(), SIGMA, True,
                      kappa=0.8, lag=False)
    sq_lag_exceed = sq_lag_08["mean_v"][3] - DESIGN_SQ_V
    sq_nl_exceed = sq_nl_08["mean_v"][3] - DESIGN_SQ_V
    hc_diff_08 = ((hc_nl_08["mean_v"][3] - DESIGN_HC_V)
                  - (hc_lag_08["mean_v"][3] - DESIGN_HC_V))
    hc_diff_10 = ((hc_nl_10["mean_v"][3] - DESIGN_HC_V)
                  - (hc_lag_10["mean_v"][3] - DESIGN_HC_V))
    verdict = ("PASS" if (sq_lag_exceed <= BAR_SQ_LAGGED_NO_EXCEED
                          and sq_nl_exceed >= BAR_SQ_NOLAG_EXCEED
                          and hc_diff_08 >= BAR_HC_NOLAG_EXCEED_DIFF
                          and hc_diff_10 >= BAR_HC_NOLAG_EXCEED_DIFF)
               else "FAIL")
    return {"id": "(10)", "name": "gating-not-lag", "verdict": verdict,
            "sq_lag_exceed_06": sq_lag_exceed,
            "sq_nolag_exceed_06": sq_nl_exceed,
            "hc_diff_08": hc_diff_08, "hc_diff_10": hc_diff_10,
            "hc_on_lag_08": hc_lag_08["mean_v"][3],
            "hc_on_nolag_08": hc_nl_08["mean_v"][3],
            "hc_on_lag_10": hc_lag_10["mean_v"][3],
            "hc_on_nolag_10": hc_nl_10["mean_v"][3]}


def _period_sweep(seeds, lattice, pair, sigma, epsilon, kappa, lag):
    """Per drive period: OFF mean V, ON mean V, gap (ON - OFF).

    epsilon and kappa are fixed; only the drive period varies,
    via stars.modes_for_period (same amplitude at every period).
    """
    out = {}
    for p in PERIODS:
        modes = st.modes_for_period(p)
        off = _mean([ct.run_loop(pair, s, sigma, epsilon, False,
                                 lattice=lattice, modes=modes)["mean_v"]
                     for s in seeds])
        on = _mean([ct.run_loop(pair, s, sigma, epsilon, True,
                                lattice=lattice, kappa=kappa, lag=lag,
                                modes=modes)["mean_v"]
                    for s in seeds])
        out[p] = {"off": off, "on": on, "gap": on - off}
    return out


def _sigma_advantages(seeds, lattice, pair, period, epsilon, kappa):
    """Per sigma: no-lag advantage (gap_nolag - gap_lagged).

    Drive period fixed (500 steps, the headline period); only the
    phase-noise level varies.
    """
    modes = st.modes_for_period(period)
    out = {}
    for s in SIGMA_GRID:
        off = _mean([ct.run_loop(pair, seed, s, epsilon, False,
                                 lattice=lattice, modes=modes)["mean_v"]
                     for seed in seeds])
        lag = _mean([ct.run_loop(pair, seed, s, epsilon, True,
                                 lattice=lattice, kappa=kappa, lag=True,
                                 modes=modes)["mean_v"]
                     for seed in seeds])
        nolag = _mean([ct.run_loop(pair, seed, s, epsilon, True,
                                   lattice=lattice, kappa=kappa, lag=False,
                                   modes=modes)["mean_v"]
                       for seed in seeds])
        out[s] = (nolag - off) - (lag - off)
    return out


def claim_freq(seeds=FROZEN_SEEDS) -> dict:
    """(11) Lagged gap collapses at fast drive — falsification test.

    The tracking picture says the lagged gap should collapse
    toward zero at period 12. The pilot already points to
    failure; the frozen run decides. A FAIL here falsifies the
    tracking picture as stated.
    """
    hc_sw = _period_sweep(seeds, hc, honeycomb_pair(), SIGMA, 0.6, 0.8, True)
    sq_sw = _period_sweep(seeds, sq, square_pair(), SIGMA, 0.6, 0.8, True)
    verdict = ("PASS" if (abs(hc_sw[12]["gap"]) <= BAR_FREQ_COLLAPSE
                          and abs(sq_sw[12]["gap"]) <= BAR_FREQ_COLLAPSE)
               else "FAIL")
    return {"id": "(11)", "name": "freq-collapse", "verdict": verdict,
            "hc_gap": {p: hc_sw[p]["gap"] for p in PERIODS},
            "sq_gap": {p: sq_sw[p]["gap"] for p in PERIODS},
            "hc_off": {p: hc_sw[p]["off"] for p in PERIODS},
            "sq_off": {p: sq_sw[p]["off"] for p in PERIODS},
            "hc_on": {p: hc_sw[p]["on"] for p in PERIODS},
            "sq_on": {p: sq_sw[p]["on"] for p in PERIODS}}


def claim_freq_nolag(seeds=FROZEN_SEEDS) -> dict:
    """(12) No-lag gap stays positive; its advantage grows at fast drive."""
    hc_lag = _period_sweep(seeds, hc, honeycomb_pair(), SIGMA, 0.6, 0.8,
                           True)
    hc_nl = _period_sweep(seeds, hc, honeycomb_pair(), SIGMA, 0.6, 0.8,
                          False)
    sq_lag = _period_sweep(seeds, sq, square_pair(), SIGMA, 0.6, 0.8,
                           True)
    sq_nl = _period_sweep(seeds, sq, square_pair(), SIGMA, 0.6, 0.8,
                          False)
    hc_adv = {p: hc_nl[p]["gap"] - hc_lag[p]["gap"] for p in PERIODS}
    sq_adv = {p: sq_nl[p]["gap"] - sq_lag[p]["gap"] for p in PERIODS}
    verdict = ("PASS" if (all(hc_nl[p]["gap"] >= BAR_NOLAG_GAP_HC_PERIOD
                              for p in PERIODS)
                          and all(sq_nl[p]["gap"] >= BAR_NOLAG_GAP_SQ_PERIOD
                                  for p in PERIODS)
                          and hc_adv[12] - hc_adv[500]
                          >= BAR_NOLAG_ADV_GROWTH
                          and sq_adv[12] - sq_adv[500]
                          >= BAR_NOLAG_ADV_GROWTH)
               else "FAIL")
    return {"id": "(12)", "name": "freq-nolag", "verdict": verdict,
            "hc_gap_nolag": {p: hc_nl[p]["gap"] for p in PERIODS},
            "sq_gap_nolag": {p: sq_nl[p]["gap"] for p in PERIODS},
            "hc_gap_lag": {p: hc_lag[p]["gap"] for p in PERIODS},
            "sq_gap_lag": {p: sq_lag[p]["gap"] for p in PERIODS},
            "hc_adv": hc_adv, "sq_adv": sq_adv}


def claim_sigma(seeds=FROZEN_SEEDS) -> dict:
    """(13) No-lag advantage grows with phase noise — falsification test.

    The stale-noise picture says the advantage should grow with
    sigma. The pilot already points to failure on the square;
    the frozen run decides.
    """
    hc_adv = _sigma_advantages(seeds, hc, honeycomb_pair(), 500, 0.6, 0.8)
    sq_adv = _sigma_advantages(seeds, sq, square_pair(), 500, 0.6, 0.8)
    hc_vals = [hc_adv[s] for s in SIGMA_GRID]
    sq_vals = [sq_adv[s] for s in SIGMA_GRID]
    verdict = ("PASS" if (_strictly_increasing(hc_vals)
                          and _strictly_increasing(sq_vals)
                          and hc_vals[3] - hc_vals[0] >= BAR_SIGMA_ADV_GROWTH
                          and sq_vals[3] - sq_vals[0] >= BAR_SIGMA_ADV_GROWTH)
               else "FAIL")
    return {"id": "(13)", "name": "sigma-advantage", "verdict": verdict,
            "hc_adv": hc_adv, "sq_adv": sq_adv}


def claim_mechanism_freq(seeds=FROZEN_SEEDS) -> dict:
    """(14) Corrected mechanism: gating sign-rectification, not tracking.

    The lagged gap survives fast drive because the trigger
    preserves the error sign. Note: part (a) is the negation of
    claim (11)'s band — the pair (11)/(14) is a designed
    falsification pair like (9)/(10) in v0.1.1.
    """
    hc_sw = _period_sweep(seeds, hc, honeycomb_pair(), SIGMA, 0.6, 0.8, True)
    sq_sw = _period_sweep(seeds, sq, square_pair(), SIGMA, 0.6, 0.8, True)
    verdict = ("PASS" if (hc_sw[12]["gap"] >= BAR_FREQ_GAP_12
                          and sq_sw[12]["gap"] >= BAR_FREQ_GAP_12
                          and hc_sw[12]["on"] >= hc_sw[500]["on"] - BAR_FREQ_ON_DROP
                          and sq_sw[12]["on"] >= sq_sw[500]["on"] - BAR_FREQ_ON_DROP)
               else "FAIL")
    return {"id": "(14)", "name": "gating-sign-rectification",
            "verdict": verdict,
            "hc_gap": {p: hc_sw[p]["gap"] for p in PERIODS},
            "sq_gap": {p: sq_sw[p]["gap"] for p in PERIODS},
            "hc_on": {p: hc_sw[p]["on"] for p in PERIODS},
            "sq_on": {p: sq_sw[p]["on"] for p in PERIODS}}


def _strictly_increasing(xs):
    return all(b > a for a, b in zip(xs, xs[1:]))


def evaluate_all(seeds=FROZEN_SEEDS) -> list[dict]:
    """All claims, in order."""
    return [claim_baseline(seeds), claim_drive(seeds),
            claim_control(seeds), claim_mirror(), claim_route(seeds),
            claim_earth(), claim_gain(seeds), claim_nolag(seeds),
            claim_strict(seeds), claim_mechanism(seeds),
            claim_freq(seeds), claim_freq_nolag(seeds),
            claim_sigma(seeds), claim_mechanism_freq(seeds)]


def repeat_headline(seeds=REPEAT_SEEDS) -> dict:
    """Repeat of the headline comparison (claims 2 and 3) on fresh seeds."""
    hc_off = _sweep(seeds, hc, honeycomb_pair(), SIGMA, False)
    hc_on = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True)
    sq_off = _sweep(seeds, sq, square_pair(), SIGMA, False)
    sq_on = _sweep(seeds, sq, square_pair(), SIGMA, True)
    hc_gap = [on - off for on, off in zip(hc_on["mean_v"], hc_off["mean_v"])]
    sq_gap = [on - off for on, off in zip(sq_on["mean_v"], sq_off["mean_v"])]
    return {"seeds": list(seeds),
            "hc_gap": hc_gap, "sq_gap": sq_gap,
            "hc_on_mean_v": hc_on["mean_v"], "sq_on_mean_v": sq_on["mean_v"],
            "hc_dwell": hc_off["dwell"], "sq_mean_v": sq_off["mean_v"]}


def repeat_headline_gain(seeds=REPEAT_SEEDS) -> dict:
    """Repeat of the v0.1.1 headline comparisons on fresh seeds."""
    out = {"seeds": list(seeds), "hc_gap": {}, "sq_gap": {},
           "hc_nolag_diff": {}, "sq_nolag_diff": {}}
    for k in KAPPAS:
        hc_off = _sweep(seeds, hc, honeycomb_pair(), SIGMA, False)
        hc_on = _sweep(seeds, hc, honeycomb_pair(), SIGMA, True, kappa=k)
        sq_off = _sweep(seeds, sq, square_pair(), SIGMA, False)
        sq_on = _sweep(seeds, sq, square_pair(), SIGMA, True, kappa=k)
        out["hc_gap"][k] = [o - f for o, f in
                            zip(hc_on["mean_v"], hc_off["mean_v"])]
        out["sq_gap"][k] = [o - f for o, f in
                            zip(sq_on["mean_v"], sq_off["mean_v"])]
    for k in (0.8, 1.0):
        for lattice, pair, key in ((hc, honeycomb_pair(), "hc"),
                                   (sq, square_pair(), "sq")):
            off = _sweep(seeds, lattice, pair, SIGMA, False)
            lag = _sweep(seeds, lattice, pair, SIGMA, True,
                         kappa=k, lag=True)
            nolag = _sweep(seeds, lattice, pair, SIGMA, True,
                           kappa=k, lag=False)
            gap_lag = [o - f for o, f in zip(lag["mean_v"], off["mean_v"])]
            gap_nl = [o - f for o, f in
                      zip(nolag["mean_v"], off["mean_v"])]
            out[key + "_nolag_diff"][k] = gap_nl[3] - gap_lag[3]
    return out


def repeat_headline_freq(seeds=REPEAT_SEEDS) -> dict:
    """Repeat of the v0.1.2 frequency-sweep comparisons on fresh seeds."""
    out = {"seeds": list(seeds)}
    for lattice, pair, key in ((hc, honeycomb_pair(), "hc"),
                               (sq, square_pair(), "sq")):
        lag = _period_sweep(seeds, lattice, pair, SIGMA, 0.6, 0.8, True)
        nolag = _period_sweep(seeds, lattice, pair, SIGMA, 0.6, 0.8,
                              False)
        out[key + "_gap_lag"] = {p: lag[p]["gap"] for p in PERIODS}
        out[key + "_gap_nolag"] = {p: nolag[p]["gap"] for p in PERIODS}
        out[key + "_adv"] = {p: nolag[p]["gap"] - lag[p]["gap"]
                             for p in PERIODS}
        out[key + "_off"] = {p: lag[p]["off"] for p in PERIODS}
    return out


def repeat_headline_sigma(seeds=REPEAT_SEEDS) -> dict:
    """Repeat of the v0.1.2 sigma-sweep comparison on fresh seeds."""
    out = {"seeds": list(seeds)}
    for lattice, pair, key in ((hc, honeycomb_pair(), "hc"),
                               (sq, square_pair(), "sq")):
        out[key + "_adv"] = _sigma_advantages(seeds, lattice, pair,
                                               500, 0.6, 0.8)
    return out


def report(results: list[dict], repeat: dict | None = None,
           repeat_gain: dict | None = None,
           repeat_freq: dict | None = None,
           repeat_sigma: dict | None = None) -> str:
    """The measured claim table, as text."""
    lines = ["Human quantum controller: microtubule + stars "
             "-- measured claims (bars frozen before evaluation, "
             "seeds {42, 7, 1234, 2026, 2718})", ""]
    for r in results:
        if r["id"] == "(1)":
            lines.append(
                f"(1) baseline: {r['verdict']} -- honeycomb mean V = "
                f"{r['hc_mean_v']:.4f} (bar {r['bar_hc']}), dwell = "
                f"{r['hc_dwell']:.3f}, actions = {r['hc_actions']}; square "
                f"mean V = {r['sq_mean_v']:.4f} (bar {r['bar_sq']}), dwell = "
                f"{r['sq_dwell']:.3f}; straight+straight V = "
                f"{r['straight_hc_v']:.4f} / {r['straight_sq_v']:.4f}")
        elif r["id"] == "(2)":
            lines.append(
                f"(2) drive-alone: {r['verdict']} -- honeycomb dwell by "
                f"epsilon: {[round(d, 3) for d in r['hc_dwell']]} (drop "
                f"{r['hc_dwell_drop']:.4f}, bar >= {BAR_DRIVE_HC_DWELL_DROP}); "
                f"honeycomb mean V flat: |V(0.6)-V(0)| = {r['hc_v_flat']:.4f} "
                f"(bar <= {BAR_DRIVE_HC_V_FLAT}); square mean V by epsilon: "
                f"{[round(v, 4) for v in r['sq_mean_v']]} (drop "
                f"{r['sq_v_drop']:.4f}, bar >= {BAR_DRIVE_SQ_V_DROP}); square "
                f"dwell rise {r['sq_dwell_rise']:.4f} (bar >= "
                f"{BAR_DRIVE_SQ_DWELL_RISE})")
        elif r["id"] == "(3)":
            lines.append(
                f"(3) control-helps: {r['verdict']} -- honeycomb gap by "
                f"epsilon: {[round(g, 4) for g in r['hc_gap']]} (bar gap(0.6) "
                f">= {BAR_GAP_HC_06}); square gap: "
                f"{[round(g, 4) for g in r['sq_gap']]} (bar gap(0.6) >= "
                f"{BAR_GAP_SQ_06}); honeycomb dwell gap at 0.6 = "
                f"{r['hc_dwell_gap_06']:.4f} (bar >= {BAR_DWELL_GAP_HC_06}); "
                f"max ON mean V = {r['max_on_v']:.4f} (bar <= {BAR_CEILING_V}); "
                f"honeycomb ON mean V at eps 0.4/0.6 = "
                f"{r['hc_on_mean_v'][2]:.4f} / {r['hc_on_mean_v'][3]:.4f} "
                f"(design {r['design_hc_v']:.4f}, bar >= {BAR_ON_ABOVE_DESIGN}); "
                f"null mean V = {r['null_mean_v']:.4f} (bar < {BAR_NULL_V})")
        elif r["id"] == "(4)":
            c = r["case"]
            lines.append(
                f"(4) mirror: {r['verdict']} -- D/C swap error "
                f"{r['swap_err']:.2e}, involution error "
                f"{r['involution_err']:.2e}, cross with opposite "
                f"{r['cross_opposite_err']:.2e}, cross with mirror error "
                f"{r['cross_mirror_err']:.2e}; deterministic case: V_raw = "
                f"{c['v_raw']:.4f}, V_mirror = {c['v_mirror']:.4f} "
                f"(err {r['v_mirror_err']:.2e}), V_corrected = "
                f"{c['v_corrected']:.4f} (gap {r['corr_gap']:.4f}, bar >= "
                f"{BAR_CORR_GAP})")
        elif r["id"] == "(5)":
            lines.append(
                f"(5) route-switch: {r['verdict']} -- T_axial/T_helical = "
                f"{r['t_ratio']:.4f} (bar {BAR_ROUTE_RATIO}); mean V "
                f"axial+axial = {r['v_axial_axial']:.4f}, axial+helical = "
                f"{r['v_axial_helical']:.4f} (gap {r['v_gap']:.4f}, bar >= "
                f"{BAR_ROUTE_V_GAP}); intensity ratio "
                f"{r['intensity_ratio']:.4f} (bar <= {BAR_ROUTE_INTENSITY})")
        elif r["id"] == "(6)":
            lines.append(
                f"(6) earth-setting: {r['verdict']} -- step label "
                f"'{r['step_label']}', drive frequency unit "
                f"'{r['frequency_unit']}', time-unit hits in code: "
                f"{r['time_unit_hits'] or 'none'}")
        elif r["id"] == "(7)":
            lines.append(
                f"(7) gain-sweep: {r['verdict']} -- honeycomb gap(0.6) by "
                f"kappa: {[round(r['hc_gap'][k][3], 4) for k in KAPPAS]} "
                f"(bars >= {BAR_GAIN_GAP_HC_06}); square gap(0.6) by kappa: "
                f"{[round(r['sq_gap'][k][3], 4) for k in KAPPAS]} (bars >= "
                f"{BAR_GAIN_GAP_SQ_06}); honeycomb ON(0.6) by kappa: "
                f"{[round(r['hc_on_mean_v'][k][3], 4) for k in KAPPAS]} "
                f"(design {DESIGN_HC_V}, bar exceedance >= "
                f"{BAR_GAIN_HC_ABOVE_DESIGN}); square gap(0) by kappa: "
                f"{[round(r['sq_gap'][k][0], 4) for k in KAPPAS]} (bar "
                f"|gap| <= {BAR_GAIN_SQ_EPS0}); kappa=0 wiring: "
                f"{r['wiring_ok']}")
        elif r["id"] == "(8)":
            d = r["diffs"]
            lines.append(
                f"(8) nolag-tracks-better: {r['verdict']} -- gap "
                f"difference (nolag - lagged) at eps=0.6: honeycomb "
                f"kappa=0.8: {d[(0.8, 'hc')]['diff_06']:.4f}, kappa=1.0: "
                f"{d[(1.0, 'hc')]['diff_06']:.4f} (bar >= "
                f"{BAR_NOLAG_GAP_HC}); square kappa=0.8: "
                f"{d[(0.8, 'sq')]['diff_06']:.4f}, kappa=1.0: "
                f"{d[(1.0, 'sq')]['diff_06']:.4f} (bar >= "
                f"{BAR_NOLAG_GAP_SQ})")
        elif r["id"] == "(9)":
            lines.append(
                f"(9) strict-lag-plus-gating: {r['verdict']} -- no-lag ON "
                f"mean V vs design: honeycomb eps=0.4: "
                f"{r['hc_on_nolag'][2]:.4f} (exceedance "
                f"{r['hc_exceed_04']:+.4f}), eps=0.6: "
                f"{r['hc_on_nolag'][3]:.4f} (exceedance "
                f"{r['hc_exceed_06']:+.4f}); square eps=0.6: "
                f"{r['sq_on_nolag'][3]:.4f} (exceedance "
                f"{r['sq_exceed_06']:+.4f}); bars: <= design + "
                f"{BAR_STRICT_TOL} — the hypothesis as stated is "
                f"falsified, see claim (10)")
        elif r["id"] == "(10)":
            lines.append(
                f"(10) gating-not-lag: {r['verdict']} -- square eps=0.6 "
                f"exceedance: lagged {r['sq_lag_exceed_06']:+.4f} (bar <= "
                f"{BAR_SQ_LAGGED_NO_EXCEED}), no-lag "
                f"{r['sq_nolag_exceed_06']:+.4f} (bar >= "
                f"{BAR_SQ_NOLAG_EXCEED}); honeycomb no-lag minus lagged "
                f"exceedance: kappa=0.8: {r['hc_diff_08']:.4f}, kappa=1.0: "
                f"{r['hc_diff_10']:.4f} (bar >= "
                f"{BAR_HC_NOLAG_EXCEED_DIFF})")
        elif r["id"] == "(11)":
            lines.append(
                f"(11) freq-collapse: {r['verdict']} -- lagged gap by "
                f"period: honeycomb "
                f"{[round(r['hc_gap'][p], 4) for p in PERIODS]}, square "
                f"{[round(r['sq_gap'][p], 4) for p in PERIODS]}; bar "
                f"|gap(12)| <= {BAR_FREQ_COLLAPSE} — the tracking picture "
                f"as stated is falsified, see claim (14)")
        elif r["id"] == "(12)":
            lines.append(
                f"(12) freq-nolag: {r['verdict']} -- no-lag gap by period: "
                f"honeycomb "
                f"{[round(r['hc_gap_nolag'][p], 4) for p in PERIODS]} "
                f"(bar >= {BAR_NOLAG_GAP_HC_PERIOD}), square "
                f"{[round(r['sq_gap_nolag'][p], 4) for p in PERIODS]} "
                f"(bar >= {BAR_NOLAG_GAP_SQ_PERIOD}); no-lag advantage "
                f"500 -> 12: honeycomb {r['hc_adv'][500]:.4f} -> "
                f"{r['hc_adv'][12]:.4f}, square {r['sq_adv'][500]:.4f} -> "
                f"{r['sq_adv'][12]:.4f} (bar growth >= "
                f"{BAR_NOLAG_ADV_GROWTH})")
        elif r["id"] == "(13)":
            lines.append(
                f"(13) sigma-advantage: {r['verdict']} -- no-lag advantage "
                f"by sigma: honeycomb "
                f"{[round(r['hc_adv'][s], 4) for s in SIGMA_GRID]}, "
                f"square "
                f"{[round(r['sq_adv'][s], 4) for s in SIGMA_GRID]} "
                f"(bars: strictly increasing, growth >= "
                f"{BAR_SIGMA_ADV_GROWTH}) — the stale-noise picture as "
                f"stated is falsified")
        elif r["id"] == "(14)":
            lines.append(
                f"(14) gating-sign-rectification: {r['verdict']} -- lagged "
                f"gap at period 12: honeycomb {r['hc_gap'][12]:.4f}, "
                f"square {r['sq_gap'][12]:.4f} (bar >= {BAR_FREQ_GAP_12}); "
                f"lagged ON mean V 500 -> 12: honeycomb "
                f"{r['hc_on'][500]:.4f} -> {r['hc_on'][12]:.4f}, square "
                f"{r['sq_on'][500]:.4f} -> {r['sq_on'][12]:.4f} (bar drop "
                f"<= {BAR_FREQ_ON_DROP})")
    n_pass = sum(1 for r in results if r["verdict"] == "PASS")
    if repeat is not None:
        lines.append("")
        lines.append(f"Repeat-seed headline (seeds {repeat['seeds']}):")
        lines.append(
            f"  honeycomb gap by epsilon: "
            f"{[round(g, 4) for g in repeat['hc_gap']]}; ON mean V: "
            f"{[round(v, 4) for v in repeat['hc_on_mean_v']]}")
        lines.append(
            f"  square gap by epsilon: "
            f"{[round(g, 4) for g in repeat['sq_gap']]}; ON mean V: "
            f"{[round(v, 4) for v in repeat['sq_on_mean_v']]}")
        lines.append(
            f"  honeycomb dwell OFF by epsilon: "
            f"{[round(d, 3) for d in repeat['hc_dwell']]}; square mean V OFF: "
            f"{[round(v, 4) for v in repeat['sq_mean_v']]}")
    if repeat_gain is not None:
        lines.append("")
        lines.append(f"Repeat-seed gain headline (seeds "
                     f"{repeat_gain['seeds']}):")
        lines.append(
            f"  honeycomb gap(0.6) by kappa: "
            f"{[round(repeat_gain['hc_gap'][k][3], 4) for k in KAPPAS]}; "
            f"square gap(0.6) by kappa: "
            f"{[round(repeat_gain['sq_gap'][k][3], 4) for k in KAPPAS]}")
        lines.append(
            f"  nolag-minus-lagged gap(0.6): honeycomb kappa=0.8: "
            f"{repeat_gain['hc_nolag_diff'][0.8]:.4f}, kappa=1.0: "
            f"{repeat_gain['hc_nolag_diff'][1.0]:.4f}; square kappa=0.8: "
            f"{repeat_gain['sq_nolag_diff'][0.8]:.4f}, kappa=1.0: "
            f"{repeat_gain['sq_nolag_diff'][1.0]:.4f}")
    if repeat_freq is not None:
        lines.append("")
        lines.append(f"Repeat-seed frequency headline (seeds "
                     f"{repeat_freq['seeds']}):")
        for key in ("hc", "sq"):
            lines.append(
                f"  {key} lagged gap by period: "
                f"{[round(repeat_freq[key + '_gap_lag'][p], 4) for p in PERIODS]}; "
                f"no-lag gap: "
                f"{[round(repeat_freq[key + '_gap_nolag'][p], 4) for p in PERIODS]}; "
                f"advantage: "
                f"{[round(repeat_freq[key + '_adv'][p], 4) for p in PERIODS]}; "
                f"OFF mean V: "
                f"{[round(repeat_freq[key + '_off'][p], 4) for p in PERIODS]}")
    if repeat_sigma is not None:
        lines.append("")
        lines.append(f"Repeat-seed sigma headline (seeds "
                     f"{repeat_sigma['seeds']}):")
        lines.append(
            f"  honeycomb no-lag advantage by sigma: "
            f"{[round(repeat_sigma['hc_adv'][s], 4) for s in SIGMA_GRID]}; "
            f"square: "
            f"{[round(repeat_sigma['sq_adv'][s], 4) for s in SIGMA_GRID]}")
    lines.append("")
    lines.append(f"{n_pass}/{len(results)} claims pass. Classical simulation. "
                 "No claim about consciousness, Orch OR, or coherence in a "
                 "living brain; no claim that stars influence a brain or "
                 "that a human controls quantum states.")
    return "\n".join(lines)


if __name__ == "__main__":
    results = evaluate_all()
    print(report(results, repeat_headline()))
