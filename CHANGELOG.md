# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Changelog

## 0.1.2 (2026-12-07)

Drive-frequency sweep and phase-noise sweep. The drive modes are
now a parameter (`stars.modes_for_period(period)`: same amplitude
at every period, only the frequency changes), threaded through
`run_loop` / `run_loop_nolag` as `modes=None` (the default slow
mode, period 500 — the v0.1.0/v0.1.1 behaviour, unchanged and
asserted in a test); `stars.max_step_change` gives the exact
largest per-step drive change (0.0075 / 0.0377 / 0.1504 / 0.3106
rad per step at epsilon = 0.6 for periods 500 / 100 / 25 / 12 —
the sweep spans the crossover where the drive's per-step change
passes the relative-phase noise scale, 0.1414 at sigma = 0.1).
Classical simulation, stdlib only.

- Measured claims (bars frozen in the PREREG.md v0.1.2 addendum
  before the final run, pilot seed 99): 10/14 pass, 4 honest
  FAILs. (11) lagged-gap collapse at fast drive FAIL — the
  lagged gap does NOT collapse: honeycomb 0.0241 / 0.0281 /
  0.0293 / 0.0296 across periods 500 / 100 / 25 / 12 (it
  INCREASES with frequency), square 0.0428 / 0.0177 / 0.0174 /
  0.0222 (falls by half, then flat at +0.0222, bar |gap(12)| <=
  0.005). (12) no-lag advantage growth at fast drive FAIL — the
  no-lag gap stays positive at every period (honeycomb >= 0.0369,
  square >= 0.0433, both halves pass) but the advantage is flat:
  honeycomb 0.0128 -> 0.0134 (+0.0006), square 0.0217 -> 0.0211
  (-0.0006), bar growth >= 0.005. (13) no-lag advantage growth
  with sigma FAIL — honeycomb advantage 0.0129 / 0.0128 / 0.0149
  / 0.0199 across sigma 0.05 / 0.1 / 0.2 / 0.3 (not strictly
  increasing: a 0.0001 dip at sigma 0.1, though the 0.05 -> 0.3
  growth +0.0070 passes its bar); square 0.0264 / 0.0217 /
  0.0134 / 0.0163 (falls, growth -0.0101). (14) corrected
  mechanism PASS — gating sign-rectification, not tracking: the
  lagged gap at period 12 is 0.0296 / 0.0222 (bar >= 0.01), and
  lagged ON mean V 500 -> 12 is 0.8986 -> 0.8876 honeycomb
  (drop 0.0110, bar <= 0.02) and 0.7059 -> 0.7143 square (rises).
- The tracking picture and the stale-noise picture are falsified
  as stated, exactly as the pilot pointed, and the bars were not
  moved. The corrected mechanism: the trigger preserves the error
  sign (V rises with the error on the honeycomb, falls with it on
  the square), so a lagged correction always pushes the phase in
  the V-raising direction whatever its staleness — the controller
  is a gated sign-rectifier, not a drive tracker. Disclosed
  confound: a 400-step run at period 500 covers only 0.8 of a
  drive cycle (sampled mean drive +0.1387, i.e. +0.083 rad at
  epsilon = 0.6), which raises honeycomb OFF and lowers square
  OFF at period 500 relative to the fast periods; cross-period
  gap comparisons mix tracking with phase coverage.
- Repeat seeds {43, 8, 1235, 2027, 2719} confirm every
  direction: honeycomb lagged gap by period 0.0223 / 0.0271 /
  0.0273 / 0.0284, square 0.0395 / 0.0172 / 0.0169 / 0.0236;
  no-lag advantage 500 -> 12 honeycomb +0.0013, square -0.0035;
  sigma advantage honeycomb 0.0128 / 0.0125 / 0.0141 / 0.0194
  (same dip), square 0.0255 / 0.0233 / 0.0124 / 0.0149.
- Two test bugs were fixed during the build (my errors, not the
  code's): a local variable named `hc` in the new lab claims
  shadowed the imported honeycomb module (UnboundLocalError),
  and a test asserted the drive peaks at an integer quarter
  period (25/4 is not an integer step). No bar was moved after
  the final run; no threshold was changed.

## 0.1.1 (2026-12-07)

Gain sweep and no-lag variant. The controller's correction gain
is now a parameter kappa (default 0.8, the v0.1.0 value), and
run_loop_nolag is a clearly separate within-step loop: it
measures the CURRENT step's raw visibility, decides, corrects
the current error, and reports the corrected visibility. Both
variants face identical disturbances step by step (same draws,
same order); with control off their visibility lists are
identical. Classical simulation, stdlib only.

- Measured claims (bars frozen in the PREREG.md v0.1.1 addendum
  before the final run, pilot seed 99): 9/10 pass, 1 honest
  FAIL. (7) gain sweep PASS — lagged gap at epsilon = 0.6 grows
  with kappa on both lattices (honeycomb 0.0206 / 0.0241 /
  0.0261; square 0.0354 / 0.0428 / 0.0465), honeycomb ON mean V
  rises with kappa furthest above design at kappa = 1.0
  (0.8951 / 0.8986 / 0.9006 vs design 0.8766), square gap at
  epsilon = 0 stays near zero at every kappa (-0.0010 /
  -0.0014 / -0.0018), kappa = 0 wiring exact (ON = OFF).
  (8) no-lag tracks better PASS — no-lag gap beats lagged gap at
  epsilon = 0.6 on both lattices, kappa = 0.8 and 1.0
  (honeycomb differences 0.0128 / 0.0185; square 0.0217 /
  0.0319). (9) strict lag-plus-gating hypothesis FAIL — the
  no-lag ON mean V sits ABOVE the design value on both lattices
  (honeycomb +0.0258 at epsilon = 0.4, +0.0348 at 0.6; square
  +0.0194 at 0.6), so removing the lag does NOT remove the
  exceedance; the hypothesis as stated is falsified, exactly as
  the pilot pointed, and the bar was not moved. (10) corrected
  mechanism PASS — gating, not lag, makes the exceedance: on
  the square the lagged controller does not exceed design
  (-0.0023) while the no-lag one does (+0.0194); on the
  honeycomb the no-lag exceedance is larger than the lagged one
  by 0.0128 / 0.0185 (kappa = 0.8 / 1.0).
- Repeat seeds {43, 8, 1235, 2027, 2719} confirm the headline:
  honeycomb gap(0.6) by kappa 0.0190 / 0.0223 / 0.0244, square
  0.0339 / 0.0395 / 0.0439; no-lag minus lagged gap(0.6)
  honeycomb 0.0125 / 0.0178, square 0.0233 / 0.0325.
- One test assertion was fixed during the build (my error, not
  the code's): the no-lag baseline test asserted the no-disorder
  design values 0.8766 / 0.7082, but at sigma = 0 the pair's
  visibility is the seed's disordered value (0.8807 / 0.7113 on
  seed 99, as the v0.1.0 pilot records). No bar was moved after
  the final run; no threshold was changed.
- Deterministic hand check: correction of a -0.5 rad
  disturbance gives V = 0.8137 at kappa = 0.5 and the design
  value 0.8766 exactly at kappa = 1.0.

## 0.1.0 (2026-12-07)

First release. A human controller on Earth observes a wave state
— a superposition on the honeycomb lattice mapped onto a
13-protofilament microtubule cylinder — under phase noise and a
slow stellar-style drive, and acts by a simple rule. Classical
simulation, stdlib only.

- The wave state reuses bee-superposition-microtubule v0.1.2
  exactly (per-link law, phase per turn, visibility, frozen
  seeds {42, 7, 1234, 2026, 2718}); honeycomb.py,
  superposition.py, square.py and microtubule.py are copied
  from that package with attribution.
- The controller: measure V each step (one measurement); act
  when V falls below 0.85, applying at the next step a phase
  correction of 0.8 times the previous step's measured
  relative-phase error (lag-1, gated). The stellar-style drive
  (epsilon in {0, 0.2, 0.4, 0.6}, 0.002 cycles per step) shifts
  the other path's phase.
- Measured claims (bars frozen in PREREG.md before the final
  run, pilot seed 99): 6/6 pass. (1) baseline reproduces the bee
  numbers; (2) drive alone degrades honeycomb dwell and square
  mean V, while honeycomb mean V stays flat and square dwell
  rises — both measured, neither hidden; (3) the controller gap
  grows with epsilon on both lattices, the ceiling is V = 1, and
  on the honeycomb the gated controller pushes mean V ABOVE the
  no-disturbance design value (selective rectification — the
  draft expectation is corrected in PREREG.md, not hidden);
  the null stays dark; (4) the mirror swaps D/C exactly and
  leaves V untouched, while the phase correction raises it;
  (5) the helical route costs transmission (ratio 3.05) and
  visibility; (6) one step is one measurement, no physical time
  unit in the code.
- No bar was moved after the final run; no threshold was changed.
