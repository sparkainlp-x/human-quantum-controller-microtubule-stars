# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Changelog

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
