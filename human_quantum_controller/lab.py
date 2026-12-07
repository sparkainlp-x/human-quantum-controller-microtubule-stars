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


def _sweep(seeds, lattice, pair, sigma, control):
    """Mean V and dwell per epsilon, averaged over seeds."""
    mean_vs, dwells, actions = [], [], []
    for eps in EPSILONS:
        runs = [ct.run_loop(pair, s, sigma, eps, control, lattice=lattice)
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


def evaluate_all(seeds=FROZEN_SEEDS) -> list[dict]:
    """All claims, in order."""
    return [claim_baseline(seeds), claim_drive(seeds),
            claim_control(seeds), claim_mirror(), claim_route(seeds),
            claim_earth()]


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


def report(results: list[dict], repeat: dict | None = None) -> str:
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
    lines.append("")
    lines.append(f"{n_pass}/{len(results)} claims pass. Classical simulation. "
                 "No claim about consciousness, Orch OR, or coherence in a "
                 "living brain; no claim that stars influence a brain or "
                 "that a human controls quantum states.")
    return "\n".join(lines)


if __name__ == "__main__":
    results = evaluate_all()
    print(report(results, repeat_headline()))
