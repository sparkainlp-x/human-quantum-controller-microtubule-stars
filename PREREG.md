# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Preregistration — Human Quantum Controller: Microtubule + Stars, v0.1.0

Written BEFORE the final run. Bars are frozen here and in `lab.py`;
they must not move after the final result is seen. A claim that
fails is recorded as FAIL, honestly.

## Model (fixed)

Classical simulation toy, stdlib only. A human controller on Earth
observes a wave state — a superposition on the honeycomb lattice,
mapped onto a 13-protofilament microtubule cylinder (axial vs
helical routes, 8 nm dimer, one seam) — under two disturbances:
phase noise (decoherence sigma) and a slow stellar-style drive
(strength epsilon, frequency far from the controller's own cycle).
The controller is a simple rule, not a learned agent, not a brain
model, not a person. The "quantum controller" controls complex
amplitudes in a toy, not a real quantum state.

The wave state (reused EXACTLY from bee-superposition-microtubule
v0.1.2): per-link law T = tau^m * (1 - h)^w * prod(1 + eps_i),
tau = 0.8, eps ~ N(0, 0.05) per link, drawn from stdlib
random.Random; amplitude A = sqrt(T) * exp(i * phi), phi = m *
turn angle (pi/3 honeycomb, pi/2 square); visibility
V = |sum(A)| / sum(|A|). Fixed settings: barrier height h = 0.5,
barrier width w = 6 links, path length 6 steps. Frozen seeds:
{42, 7, 1234, 2026, 2718}. Second-seed repeat:
{43, 8, 1235, 2027, 2719}.

The controlled pair is axial + helical on the honeycomb (design
relative phase -pi/3, no-disorder V = 0.8766) and straight +
1-turn on the square (design relative phase pi/2, no-disorder
V = 0.7082). The straight + straight pair (V = 1.0000 exactly)
is the alignment reference.

Disturbances, per step t (T = 400 steps per run):
- Phase noise: each path's phase gets an independent draw
  ~ N(0, sigma) radians, fresh every step. Headline sigma = 0.1.
- Stellar-style drive: the helical (second) path's phase is
  shifted by delta(t) = epsilon * sin(2 * pi * f * t), with
  f = 0.002 cycles per step (dimensionless, period 500 steps;
  the same slow frequency as the microtubule-stars model).
  epsilon in {0, 0.2, 0.4, 0.6}. The drive is a model signal,
  not stellar data; it acts on the second path's phase only, so
  it is a differential disturbance (a common shift would leave
  V unchanged). No physical Earth/star coupling is claimed.

Controller rule (frozen): at each step the controller measures V.
If V < V_THRESH = 0.85, the controller acts: it applies, at the
NEXT step, a phase correction to the second path equal to
kappa * e, where e is the previous step's measured relative-phase
error (deviation from the design relative phase, wrapped to
(-pi, pi]) and kappa = 0.8 is the frozen correction gain. If
V >= 0.85 the controller rests (correction 0). The correction is
lag-1 by construction: it acts on the last measurement, and the
world has moved on. It corrects the deviation from the DESIGN
relative phase, not the design phase itself.

Recall (dwell): the fraction of steps with V >= RECALL_V = 0.85.
This is the analogue of the microtubule-stars dwell (fraction of
steps the cued pattern wins the projection).

Mirror operation (from the frame-lab concept; the code is
re-implemented here in stdlib math, not imported): the wave is a
slide state psi(theta) = cos(theta)|stored> + sin(theta)|kernel>
with D = cos^2(theta), C = sin^2(theta). The mirror is
theta -> pi/2 - theta: it swaps D and C exactly, and mirror twice
returns the state (involution). The opposite is theta + pi/2: it
also swaps D and C, but the wave is orthogonal to its opposite
(cross term 0) and NOT orthogonal to its mirror image (cross term
sin(2*theta)). In this package the slide angle is set from the
controlled pair: D = |A1|^2 / (|A1|^2 + |A2|^2),
C = |A2|^2 / (|A1|^2 + |A2|^2), theta = acos(sqrt(D)). The
mirror therefore swaps the two paths' intensity weights.

Earth labelling: one control step is labelled "one measurement".
No physical time unit is used anywhere in the code; the drive
frequency is in cycles per step (dimensionless). No claim is made
about human reaction time, circadian rhythm, or any physical
Earth/star coupling.

## Analytic predictions (re-derived from the model, no disorder)

- Honeycomb axial + helical: A1 = 0.125 (0 turns), A2 = 0.07155
  (5 turns, phase 5*pi/3), V = 0.8766 (frozen-seed mean in the
  bee package: 0.8767).
- Square straight + 1-turn: A1 = 0.125, A2 = 0.11180 (phase pi/2),
  V = 0.7082 (frozen-seed mean in the bee package: 0.709).
- Straight + straight: V = 1.0000 exactly, both lattices.
- Per-path transmission ratio axial/helical = 0.8^-5 = 3.05
  (no-disorder value 3.0518 with the exact tau powers).
- Total intensity ratio I(axial+helical) / I(axial+axial) = 0.475
  no-disorder (0.0297 / 0.0625).
- Deterministic mirror-vs-correction case (disturbance e = -0.5
  rad on the honeycomb pair, no disorder): V_raw = 0.7402,
  V after phase correction (kappa = 0.8 removes 0.4 rad) = 0.8528,
  gap 0.1126; V after the mirror (magnitude swap) = 0.7402,
  identical to V_raw. D = 0.7532, C = 0.2468 for the pair.

## Pilot (seed 99 only)

Pilot seed: 99, as in the bee package. The pilot was used ONLY
to check directions, on seed 99, for the drive sweeps, the
controller gaps, the route-switch numbers and the null. Pilot
values on seed 99 (single seed, sigma = 0.1 unless stated):

    Honeycomb OFF mean V by epsilon: 0.8811, 0.8851, 0.8852, 0.8816
    Honeycomb OFF dwell by epsilon:  0.838, 0.795, 0.715, 0.693
    Honeycomb ON  mean V by epsilon: 0.8858, 0.8921, 0.8991, 0.9036
    Honeycomb ON  dwell by epsilon:  0.855, 0.850, 0.818, 0.800
    Honeycomb gaps (ON - OFF):       0.0047, 0.0070, 0.0138, 0.0220
    Square OFF mean V by epsilon:    0.7061, 0.6946, 0.6796, 0.6613
    Square OFF dwell by epsilon:     0.003, 0.007, 0.068, 0.193
    Square ON  mean V by epsilon:    0.7086, 0.7068, 0.7046, 0.7077
    Square gaps (ON - OFF):          0.0025, 0.0122, 0.0250, 0.0464
    Honeycomb baseline (sigma = 0, eps = 0): mean V 0.8807, dwell 1.0,
      controller acts 0 times.
    Square baseline (sigma = 0, eps = 0): mean V 0.7113, dwell 0.0,
      controller acts on all 400 steps (design V 0.7082 < 0.85).
    Route switch (sigma = 0.1, eps = 0.3, OFF, seed 99):
      V(axial+axial) = 0.9913, V(axial+helical) = 0.8857,
      gap 0.1056; intensity ratio 0.5098.
    Null (100 scrambled paths, controller ON, seed 99):
      mean V = 0.0858.

Disclosure: the pilot used seed 99 ONLY. No frozen-seed or
second-seed value was printed or seen before the bars below were
frozen. The bars below were set from the analytic predictions and
the pilot directions with wide margins, not tuned to the pilot
numbers: every gap bar below is at most half the pilot gap, and
every band is at least ~0.02 wide around its expected value.

## CORRECTION to the draft expectation for claim (3)

The draft for this experiment expected the controller NEVER to
restore V to the no-disturbance value (V(ON) < V(no disturbance)).
The pilot shows that expectation is WRONG on the honeycomb, and
why: the controller acts only when V falls below the threshold,
and on the honeycomb low V means a negative phase error (V rises
with the error near the design phase, slope about +0.23/rad), so
the correction systematically removes the bad tail while keeping
the good tail — selective rectification. The pilot's honeycomb
ON mean V (0.8991 at eps = 0.4, 0.9036 at eps = 0.6) sits ABOVE
the no-disturbance design value 0.8767. The true ceiling is V = 1
(perfect alignment), never the design value. Claim (3) below is
therefore preregistered with the CORRECTED direction (ON exceeds
the design value on the honeycomb at eps = 0.4 and 0.6), and the
draft bar is recorded here as falsified by the pilot, not hidden.
On the square the same mechanism is weaker (design phase pi/2,
threshold far above the design value); no bar is set on V_ON vs
design there — the value is reported.

## Claims, directions, bars

### (1) Baseline: no control, no drive
Direction: V stays at the bee-package baseline. Bars: honeycomb
axial + helical, sigma = 0, eps = 0, controller OFF: mean V over
400 steps in [0.86, 0.89] (expected 0.8767); dwell = 1.0 exactly;
controller actions = 0. Square straight + 1-turn, sigma = 0,
eps = 0, controller OFF: mean V in [0.69, 0.72] (expected 0.709);
dwell = 0.0 exactly. Straight + straight: V = 1.0000 exactly on
both lattices.

### (2) Drive alone degrades (controller OFF, sigma = 0.1)
Direction: the drive degrades recall/visibility — but WHICH
metric falls depends on the lattice, and the pilot shows it, so
the bars are per lattice and per metric:
- Honeycomb: DWELL falls monotonically with epsilon: dwell
  strictly decreasing across epsilon = 0, 0.2, 0.4, 0.6; dwell
  (eps = 0.6) <= dwell (eps = 0) - 0.05 (pilot drop 0.145).
  Mean V does NOT fall on the honeycomb: the drive moves V both
  ways around the design phase, so preregistered as a non-effect:
  |mean V (eps = 0.6) - mean V (eps = 0)| <= 0.02 (pilot
  difference 0.0005).
- Square: MEAN V falls monotonically with epsilon: mean V
  strictly decreasing across the grid; mean V (eps = 0.6) <=
  mean V (eps = 0) - 0.02 (pilot drop 0.0448). Dwell RISES with
  epsilon on the square (the drive sometimes aligns the phases
  above the threshold): dwell (eps = 0.6) >= dwell (eps = 0) +
  0.05 (pilot rise 0.190) — reported as a finding, not a failure
  of the drive: the drive is a disturbance to mean V and a
  sometimes-aligner of the tail, and the two are different facts.
This replicates the microtubule-stars negative result in the
sense that matters: recall (dwell) on the honeycomb falls with
drive strength, as their dwell fell 0.391 -> 0.297. No claim is
made that the drive helps the brain; the square dwell rise is a
property of this toy's threshold, stated as such.

### (3) Control helps, within limits (sigma = 0.1)
Direction: the controller gap grows with epsilon, on both
lattices. Bars: gap(eps) = mean V(ON) - mean V(OFF):
gap(0.6) >= 0.01 (honeycomb; pilot 0.0220) and >= 0.02 (square;
pilot 0.0464); gap non-decreasing across epsilon = 0, 0.2, 0.4,
0.6 on both lattices (pilot honeycomb 0.0047, 0.0070, 0.0138,
0.0220; square 0.0025, 0.0122, 0.0250, 0.0464). Honeycomb dwell
gap at eps = 0.6: dwell(ON) - dwell(OFF) >= 0.05 (pilot 0.107).
Ceiling (CORRECTED, see above): mean V(ON) < 1.0 at every epsilon
on both lattices (bar <= 0.95; pilot maximum 0.9036). On the
honeycomb, mean V(ON) EXCEEDS the no-disturbance design value
0.8767 at eps = 0.4 and eps = 0.6 (bars: V_ON >= 0.88 at both;
pilot 0.8991, 0.9036) — selective rectification, not restoration.
Null: with scrambled phases (100 equal paths, random phases each
step) and the controller ON, mean V < 0.15 (pilot 0.0858) — the
controller cannot create visibility out of disorder, because its
correction is built from the previous step's measurement and the
phases are re-drawn every step.

### (4) Mirror operation
Direction: the mirror swaps D and C exactly and leaves V
untouched; the phase correction is what raises V. Bars, on the
theta grid {0, pi/12, pi/6, pi/4, pi/3, 5*pi/12, pi/2}:
(a) |D(mirror(theta)) - C(theta)| <= 1e-12 and
|C(mirror(theta)) - D(theta)| <= 1e-12; (b) involution
|mirror(mirror(theta)) - theta| <= 1e-12; (c) V invariance:
swapping the two paths' magnitudes leaves V unchanged,
|V_after - V_before| <= 1e-12 (deterministic case, no disorder);
(d) deterministic case (disturbance e = -0.5 rad, no disorder):
V_mirror - V_raw = 0 within 1e-12, while V_corrected - V_raw
>= 0.05 (analytic 0.1126); (e) mirror vs opposite:
cross(theta, opposite(theta)) = 0 within 1e-12, and
cross(theta, mirror(theta)) = sin(2*theta) within 1e-12.

### (5) Route switch
Direction: switching to the weaker (helical) route costs
transmission and visibility; the controller must not gain V by
switching to the weaker route. Bars: (a) per-path transmission
ratio T_axial / T_helical in [2.5, 3.6] (analytic 0.8^-5 = 3.05;
pilot 3.0518); (b) under sigma = 0.1, eps = 0.3, controller OFF:
mean V(axial+helical) < mean V(axial+axial) by >= 0.05 (pilot
gap 0.1056); (c) total intensity ratio
I(axial+helical) / I(axial+axial) <= 0.6 (analytic no-disorder
0.475; pilot 0.5098).

### (6) Earth setting
Direction: the controller's cycle is Earth labelling only. Bars
(definitional, checked by a test that scans the package):
one control step is labelled "one measurement"
(STEP_LABEL = "one measurement"); no physical time unit appears
in any .py file (no "second", "minute", "hour", "day", "week",
"circadian", "reaction time", "millisecond" outside the
honest-limits text); the drive frequency is stated in cycles per
step (dimensionless); the README and PREREG state explicitly that
no claim is made about human reaction time, circadian rhythm, or
any physical Earth/star coupling.

## Robustness to be reported

- Distance from each measured value to its nearest bar.
- Second-seed repeat of the headline comparison (claims 2 and 3,
  controller ON vs OFF) on seeds {43, 8, 1235, 2027, 2719}:
  report mean and spread against the frozen-seed run.
- One swept row recomputed by hand (deterministic mirror-vs-
  correction case: V_raw = 0.7402, V_corrected = 0.8528) and
  compared with the helper output.
- Baseline check: at tau = 0.8 the reused bee machinery must
  reproduce the bee v0.1.0/v0.1.1 numbers (V = 0.8767 honeycomb
  pair, 0.709 square pair, T ratio 3.05) — asserted in a test.

## What this package does NOT claim

Classical simulation. The "human" is a control rule, not a
person or a brain. The "quantum controller" controls complex
amplitudes in a toy, not a real quantum state. No claim is made
that microtubules in a living brain are coherent, that stars
influence the brain, or that a human can control quantum states.
The stellar drive is a model signal, not stellar data; the
microtubule-stars finding it replicates is that unstructured slow
drive degrades recall (their dwell 0.391 -> 0.297 as epsilon
0 -> 0.6, no 1:1 phase locking, PLV ~ 0.006). Orch OR (Penrose &
Hameroff) is UNPROVEN: no coherence time in a living neuron has
ever been measured; warm coherence is suggestive in vitro only
(Babcock 2024 superradiance, Kalra 2023 exciton migration
6.6 nm); the parameter-free Diosi-Penrose model is excluded by
XENONnT 2026; Penrose's 2020 Nobel was for black-hole formation,
not Orch OR. The microtubule link is a geometric mapping analogy;
honeycomb is bee geometry, not tubulin geometry.
