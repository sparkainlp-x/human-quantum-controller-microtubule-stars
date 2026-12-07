# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Human Quantum Controller — Microtubule + Stars

**CLASSICAL simulation toy, stdlib only. No claim about physical
reality, no claim about consciousness, Orch OR, or coherence in a
living brain. No claim that stars influence a brain, or that a
human can control quantum states. The "human" is a control rule,
not a person or a brain.**

A human controller on Earth observes a wave state — a
superposition on the honeycomb lattice mapped onto a
13-protofilament microtubule cylinder (axial vs helical routes,
8 nm dimer, one seam) — under two disturbances: phase noise
(decoherence sigma) and a slow stellar-style drive (strength
epsilon, 0.002 cycles per step). Each step the controller
measures the visibility V and may act. The controller is a simple
rule, not a learned agent and not a brain model.

## The model

The wave state is reused EXACTLY from bee-superposition-
microtubule v0.1.2: per-link law T = tau^m * (1 - h)^w *
prod(1 + eps_i), tau = 0.8, phase per turn = the turn angle
(pi/3 honeycomb, pi/2 square), V = |sum(A)| / sum(|A|),
A = sqrt(T) * exp(i * phi). Fixed settings: h = 0.5, w = 6,
6 steps, frozen seeds {42, 7, 1234, 2026, 2718}. The controlled
pair is axial + helical on the honeycomb (design relative phase
-pi/3, no-disorder V = 0.8766) and straight + 1-turn on the
square (design relative phase pi/2, no-disorder V = 0.7082).

Disturbances, per step (T = 400 steps per run, one step is one
measurement):
- Phase noise: each path's phase gets an independent draw
  ~ N(0, sigma) radians, fresh every step. Headline sigma = 0.1.
- Stellar-style drive: the other path's phase is shifted by
  delta(t) = epsilon * sin(2 * pi * 0.002 * t), epsilon in
  {0, 0.2, 0.4, 0.6}. The drive is a model signal, not stellar
  data; it acts on the other path's phase only, so it is a
  differential disturbance. Its period is 500 steps — slow
  against the controller's one-correction-per-step cycle.

Controller rule (frozen): measure V each step. If V < 0.85, act:
apply at the NEXT step a phase correction to the other path
equal to 0.8 times the previous step's measured relative-phase
error (deviation from the design relative phase). If V >= 0.85,
rest (correction 0). The correction is lag-1 by construction:
it acts on the last measurement, and the world has moved on.

v0.1.1 generalises the gain to a parameter kappa (default 0.8)
and adds a within-step (no-lag) variant: it measures the
CURRENT step's raw visibility first, decides, corrects the
current error, and reports the corrected visibility. Both
variants face identical disturbances step by step; only the
timing of the correction differs.

Recall (dwell): the fraction of steps with V >= 0.85 — the
analogue of the microtubule-stars dwell.

Mirror operation (from the frame-lab concept, re-implemented in
stdlib math): the wave is a slide state psi(theta) =
cos(theta)|stored> + sin(theta)|kernel> with D = cos^2(theta),
C = sin^2(theta). The mirror is theta -> pi/2 - theta: it swaps
D and C exactly, and mirror twice returns the state. In this
package the slide angle is set from the controlled pair (D is
the first path's share of the intensity), so the mirror swaps
the two paths' intensity weights — and, because visibility is
symmetric in the two paths, it leaves V unchanged.

## Measured claims (v0.1.0 + v0.1.1)

Bars frozen before evaluation (see PREREG.md; pilot seed 99).
51/51 tests pass. **9/10 claims pass, 1 honest FAIL** — claim (9)
falsifies the strict lag-plus-gating hypothesis, as the pilot
pointed; the bar was not moved.

| Claim | Result |
|---|---|
| (1) Baseline: no control, no drive | **PASS** — honeycomb mean V = 0.8767 (bar [0.86, 0.89]), dwell = 1.000, controller actions = 0; square mean V = 0.7089 (bar [0.69, 0.72]), dwell = 0.000; straight + straight V = 1.0000 exactly on both lattices |
| (2) Drive alone degrades (OFF, sigma = 0.1) | **PASS** — honeycomb dwell by epsilon: 0.785, 0.735, 0.667, 0.653 (drop 0.1315, bar >= 0.05); honeycomb mean V flat: \|V(0.6) - V(0)\| = 0.0006 (bar <= 0.02); square mean V by epsilon: 0.7086, 0.6970, 0.6818, 0.6631 (drop 0.0455, bar >= 0.02); square dwell RISES 0.1815 (bar >= 0.05) — the drive is a disturbance to square mean V and a sometimes-aligner of the square tail; both are measured, neither hidden |
| (3) Control helps, within limits (sigma = 0.1) | **PASS** — honeycomb gap (ON - OFF) by epsilon: 0.0061, 0.0086, 0.0154, 0.0241 (bar gap(0.6) >= 0.01); square gap: -0.0014, 0.0083, 0.0220, 0.0428 (bar gap(0.6) >= 0.02); honeycomb dwell gap at epsilon = 0.6 is 0.1215 (bar >= 0.05); max ON mean V = 0.8986 (bar <= 0.95); honeycomb ON mean V at epsilon 0.4/0.6 = 0.8938 / 0.8986, ABOVE the design value 0.8766 (bar >= 0.88) — selective rectification, see below; null mean V = 0.0897 (bar < 0.15) |
| (4) Mirror operation | **PASS** — D/C swap error 2.22e-16, involution error 1.11e-16, cross with opposite 2.83e-16, cross with mirror error 6.12e-17 (all bars <= 1e-12); deterministic case (disturbance -0.5 rad, no disorder): V_raw = 0.7402, V_mirror = 0.7402 (err 0.00), V_corrected = 0.8528 (gap 0.1126, bar >= 0.05) |
| (5) Route switch | **PASS** — T_axial / T_helical = 3.0518 (bar [2.5, 3.6]); mean V axial + axial = 0.9915, axial + helical = 0.8787 (gap 0.1128, bar >= 0.05); intensity ratio 0.4868 (bar <= 0.6) |
| (6) Earth setting | **PASS** — one step is labelled "one measurement", drive frequency unit is "cycles/step", no physical time-unit word in any .py file |
| (7) Gain sweep (lagged, threshold 0.85, sigma = 0.1) | **PASS** — gap at epsilon = 0.6 grows with kappa on both lattices: honeycomb 0.0206 / 0.0241 / 0.0261 (kappa 0.5 / 0.8 / 1.0), square 0.0354 / 0.0428 / 0.0465; honeycomb ON mean V at epsilon = 0.6 rises with kappa, furthest above design at kappa = 1.0 (0.8951 / 0.8986 / 0.9006 vs design 0.8766); square gap at epsilon = 0 stays near zero at every kappa (-0.0010 / -0.0014 / -0.0018); kappa = 0 wiring exact (ON = OFF) |
| (8) No-lag tracks better (kappa = 0.8 and 1.0) | **PASS** — no-lag gap minus lagged gap at epsilon = 0.6: honeycomb 0.0128 / 0.0185, square 0.0217 / 0.0319 — removing the lag improves tracking on both lattices |
| (9) Strict lag-plus-gating hypothesis — FALSIFICATION TEST | **FAIL** — no-lag ON mean V sits ABOVE the design value on both lattices (honeycomb +0.0258 at epsilon = 0.4, +0.0348 at epsilon = 0.6; square +0.0194 at epsilon = 0.6; bars: at or below design + 0.002). Removing the lag does NOT remove the exceedance. The hypothesis as stated is falsified; the bar was not moved, the claim is not relabelled |
| (10) Corrected mechanism — gating, not lag, makes the exceedance | **PASS** — on the square at epsilon = 0.6, kappa = 0.8, the lagged controller does NOT exceed design (-0.0023) while the no-lag one DOES (+0.0194); on the honeycomb the no-lag exceedance is larger than the lagged one by 0.0128 (kappa = 0.8) and 0.0185 (kappa = 1.0). The honeycomb half is claim (8) restated against the design reference, not an independent measurement |

### Repeat-seed headline (seeds {43, 8, 1235, 2027, 2719})

- Honeycomb gap by epsilon: 0.0056, 0.0076, 0.0139, 0.0223
  (frozen-seed gaps 0.0061, 0.0086, 0.0154, 0.0241; spreads
  0.0005, 0.0011, 0.0015, 0.0018); ON mean V 0.8825, 0.8888,
  0.8956, 0.9005 — above the design value at epsilon 0.4/0.6,
  as in the frozen run.
- Square gap by epsilon: -0.0017, 0.0079, 0.0214, 0.0395
  (spreads 0.0003, 0.0005, 0.0006, 0.0032); ON mean V 0.7088,
  0.7071, 0.7058, 0.7056.
- Honeycomb dwell OFF by epsilon: 0.811, 0.760, 0.689, 0.660
  (drop 0.1515); square mean V OFF: 0.7105, 0.6992, 0.6843,
  0.6661 (drop 0.0444). The drive directions repeat.

### Repeat-seed gain headline (seeds {43, 8, 1235, 2027, 2719})

- Honeycomb gap(0.6) by kappa: 0.0190, 0.0223, 0.0244
  (frozen-seed gaps 0.0206, 0.0241, 0.0261; spreads 0.0016,
  0.0018, 0.0017); square gap(0.6) by kappa: 0.0339, 0.0395,
  0.0439 (spreads 0.0015, 0.0033, 0.0026). The gap grows with
  kappa on fresh seeds too.
- No-lag minus lagged gap(0.6): honeycomb kappa = 0.8: 0.0125,
  kappa = 1.0: 0.0178 (spreads 0.0003, 0.0007); square
  kappa = 0.8: 0.0233, kappa = 1.0: 0.0325 (spreads 0.0016,
  0.0006). Removing the lag improves tracking on fresh seeds
  too.

Nearest-bar distances (v0.1.1): no value sits within 0.001 of
a bar. Closest calls are (7)'s square gap difference
0.8 -> 1.0, 0.0037 against a 0.002 bar (distance 0.0017), and
the honeycomb gap difference 0.8 -> 1.0, 0.0020 against a
0.0005 bar (distance 0.0015); claim (10)'s square lagged
exceedance -0.0023 sits 0.0043 from its <= 0.002 bar. Claim
(9) fails by 0.017–0.033, not a close call.

## The reading in one sentence

**The controller can help and it cannot create: a lag-1,
threshold-gated rule tracks the slow stellar-style drive (its
gap grows with drive strength and with gain on both lattices)
but cannot track fresh phase noise — and because it acts only
on the low-visibility tail, it pushes the honeycomb mean
visibility above the undisturbed design value, while scrambled
phases stay dark no matter what it does. v0.1.1 adds the
correction: the exceedance comes from the gating, not the lag
— removing the lag makes the tracking better and the exceedance
bigger, on both lattices.**

Two honest notes the pilot forced into the open. First, the
draft expectation for claim (3) — that the controller never
restores V to the no-disturbance value — was WRONG on the
honeycomb, and PREREG.md records the correction: the gated
controller's honeycomb ON mean V (0.8938 at epsilon 0.4,
0.8986 at 0.6) sits above the design value 0.8767, because it
selectively removes the bad tail while keeping the good tail.
The true ceiling is V = 1 (perfect alignment), never the design
value. Second, the drive does not degrade every metric on every
lattice: honeycomb mean V is flat in epsilon (the drive moves V
both ways around the design phase) while honeycomb dwell falls,
and square dwell rises with epsilon (the drive sometimes aligns
the square pair above the threshold) while square mean V falls.
The microtubule-stars negative result is replicated where it
lives — recall (dwell) on the honeycomb falls with drive
strength, as their dwell fell 0.391 -> 0.297 — and the rest is
reported, not hidden. A third small note: the square gap at
epsilon = 0 is slightly negative (-0.0014 frozen, -0.0017 on
repeat seeds) — with no drive to track, the lag-1 correction
adds stale noise; the gap turns positive as the drive grows.

v0.1.1 adds three more honest notes. First, claim (9) FAILS on
the frozen run, as the pilot pointed: the no-lag ON mean V
sits above the design value on both lattices (honeycomb
+0.0258 / +0.0348 at epsilon 0.4 / 0.6, square +0.0194 at
epsilon 0.6, kappa = 0.8), so the strict lag-plus-gating
hypothesis — removing the lag removes the exceedance — is
falsified as stated. The corrected mechanism (claim 10) is that
the exceedance comes from gating: the controller acts only on
the low tail, so the good tail above design survives while the
bad tail is raised toward design, and the mean ends up above
design in both variants. The lag dampens the exceedance rather
than causing it, because a stale correction sometimes pushes
the phase the wrong way. On the square this is sharpest: the
lagged controller does not exceed design at all (-0.0023)
while the no-lag one does (+0.0194). Second, the square gap at
epsilon = 0 changes sign by seed (frozen -0.0010 / -0.0014 /
-0.0018 across kappa; pilot seed 99 +0.0015 / +0.0025 /
+0.0030) — only its smallness is robust, which is why claim
(7) bars a band around zero, not a sign. Third, the honeycomb
half of claim (10) is claim (8) restated against the design
reference, not an independent measurement, like claim (5)'s
visibility half in v0.1.0.

## Run it

```bash
make test    # 51 tests, stdlib unittest
make run     # full claim table, with the repeat-seed headlines
```

Requires Python >= 3.10. Stdlib only — no NumPy, no network.

## Files

- `human_quantum_controller/stars.py` — the stellar-style drive
  (slow multi-mode oscillation, cycles per step, a model).
- `human_quantum_controller/human.py` — the controller rule
  (threshold, gain, Earth labelling) and the mirror (D/C swap,
  involution, mirror vs opposite).
- `human_quantum_controller/controller.py` — the measure/act
  loop, the scrambled-phase null, the deterministic
  mirror-vs-correction case; v0.1.1 adds the gain parameter
  kappa, the within-step loop `run_loop_nolag`, and the
  deterministic correction case at any gain.
- `human_quantum_controller/microtubule.py` — the
  13-protofilament cylinder mapping, copied from
  bee-superposition-microtubule v0.1.2 with attribution.
- `human_quantum_controller/honeycomb.py`,
  `superposition.py`, `square.py` — the wave machinery, copied
  from bee-superposition-microtubule v0.1.2 with attribution.
- `human_quantum_controller/lab.py` — the measured claims (1)–(10)
  and the repeat-seed headlines.
- `PREREG.md` — the preregistration: claims, bars, pilot seed,
  directions, and the corrected claim (3) ceiling, written
  before the final run; the v0.1.1 addendum preregisters the
  gain sweep and the no-lag variant, including the falsified
  claim (9).

## Honest limits

Classical simulation. The "human" is a control rule, not a
person or a brain. The "quantum controller" controls complex
amplitudes in a toy, not a real quantum state. No claim is made
that microtubules in a living brain are coherent, that stars
influence the brain, or that a human can control quantum states.
The stellar drive is a model signal, not stellar data.

- Orch OR (Penrose & Hameroff, cited only as the theory source)
  is UNPROVEN: no coherence time in a living neuron has ever
  been measured. The deep-research verdict (Dec 2026) is that
  Orch OR is speculative / not supported on current evidence —
  warm coherence is suggestive in vitro only (Babcock et al.
  2024 superradiance; Kalra et al. 2023 exciton migration
  6.6 nm), the parameter-free Diosi-Penrose model is excluded
  by XENONnT 2026 (R0 > 4.5e-10 m, 95% CL, ~90x above the
  parameter-free value), and Penrose's 2020 Nobel was for
  black-hole formation, not Orch OR.
- The microtubule link is a geometric mapping analogy. Honeycomb
  is bee geometry, not tubulin geometry. The seam rule (one
  extra turn factor per crossing) is a designed rule of this toy.
- The geometric phase (pi/3 per turn) and the turn factor (0.8)
  are designed parameters, not measured physical constants. The
  disorder is a 5% per-link jitter averaged over 5 seeds.
- The controller's correction gain (0.8) and threshold (0.85)
  are designed parameters. The lag-1 rule and the threshold
  gating are what produce selective rectification on the
  honeycomb; a different rule would give a different result.
  v0.1.1 varies the gain (0.5 / 0.8 / 1.0) and removes the lag
  (within-step correction) to test which part of the rule makes
  the exceedance: the answer is the gating, not the lag.
- Earth labelling is labelling only: one step is one
  measurement. No claim is made about human reaction time,
  circadian rhythm, or any physical Earth/star coupling.
- Brisson sole author. No partner, funding, or endorsement exists.
