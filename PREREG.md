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

## v0.1.1 addendum — gain sweep and no-lag variant

Written BEFORE the v0.1.1 final run. The v0.1.0 text above is
untouched; claims (1)–(6), their bars and their results stand.
No new-quantity code has been run on the frozen seeds
{42, 7, 1234, 2026, 2718} or the repeat seeds
{43, 8, 1235, 2027, 2719} before this addendum was written; the
pilot below used seed 99 only.

### Model additions (fixed)

Gain: the controller's correction gain is now a parameter kappa
(default KAPPA = 0.8, the v0.1.0 value). run_loop(..., kappa)
runs the same lag-1 loop with a different gain; kappa = 0 is a
wiring check (the correction is identically zero, so ON must
equal OFF exactly, visibility list for visibility list).

No-lag variant: run_loop_nolag is a clearly separate code path,
not a flag flip inside the lagged loop. Its definition, fixed
here: at each step t it (1) draws the same disturbances as the
lagged loop would at that step (same rng formula, seed * 1000 +
7, n1 then n2, same drive delta(t)), (2) measures the RAW
visibility of the CURRENT step with no correction applied yet,
(3) decides from that raw visibility (act when V_pre < 0.85),
(4) if acting, applies a correction of kappa times the CURRENT
step's measured relative-phase error to the other path's phase,
and (5) reports the CORRECTED visibility for the step. Dwell in
both variants counts the reported (post-correction) visibility.
With control off, the two loops return identical visibility
lists, because the disturbances are identical and no correction
is ever applied. The two variants therefore face identical
disturbances step by step; only the timing of the correction
differs. No-lag is also run at kappa = 1.0 (in addition to 0.8):
at kappa = 1.0 a within-step correction removes the whole
measured error of the acting step.

### Analytic derivations (re-derived from the model, no disorder)

Deterministic correction case (honeycomb axial + helical,
disturbance -0.5 rad on the other path, a1 = 0.125,
a2 = 0.125 * 0.8**2.5 = 0.0715542, design relative phase -pi/3,
design V = 0.8766): V_raw = 0.7402; V after a correction of
kappa of the disturbance is V(design + (1 - kappa) * (-0.5)):
kappa = 0.5 gives 0.8137, kappa = 0.8 gives 0.8528 (the v0.1.0
value), kappa = 1.0 gives 0.8766 exactly (the design value).
Computed by raw arithmetic, independent of the package helper;
the test recomputes it the same way.

Why a no-lag acting step cannot overshoot the design value:
the correction removes kappa of the CURRENT step's error, so
the residual error keeps the sign of the measured error; while
the error stays inside the monotonic region around the design
phase (which the headline noise sigma = 0.1 and drive epsilon
<= 0.6 satisfy), the corrected visibility sits between the raw
visibility and the design visibility. The no-lag variant can
still push the MEAN above design, because it acts only on the
low-visibility tail: resting steps keep their raw visibility,
which includes the good tail above design, while acting steps
are raised toward design. That is the GATING mechanism, present
in both variants. The LAG mechanism is different: a lagged
correction is built from the PREVIOUS step's error, whose noise
component is uncorrelated with the current step's error, so it
sometimes pushes the phase the wrong way and adds stale noise.
Which of the two makes the exceedance is what claims (9) and
(10) test.

### Pilot (seed 99 only)

Pilot seed: 99, as in v0.1.0. The pilot was used ONLY to check
directions, on seed 99, for the gain sweep and the no-lag
comparison. Pilot values on seed 99 (sigma = 0.1):

    Lagged gain sweep, honeycomb gap by epsilon:
      kappa=0.5: 0.0031, 0.0052, 0.0110, 0.0186
      kappa=0.8: 0.0047, 0.0070, 0.0138, 0.0220
      kappa=1.0: 0.0057, 0.0079, 0.0149, 0.0231
    Lagged gain sweep, honeycomb ON mean V by epsilon:
      kappa=0.5: 0.8842, 0.8903, 0.8962, 0.9002
      kappa=0.8: 0.8858, 0.8921, 0.8991, 0.9036
      kappa=1.0: 0.8868, 0.8930, 0.9001, 0.9046
    Lagged gain sweep, square gap by epsilon:
      kappa=0.5: 0.0015, 0.0078, 0.0174, 0.0398
      kappa=0.8: 0.0025, 0.0122, 0.0250, 0.0464
      kappa=1.0: 0.0030, 0.0148, 0.0300, 0.0527
    Lagged gain sweep, square ON mean V by epsilon:
      kappa=0.5: 0.7076, 0.7023, 0.6970, 0.7011
      kappa=0.8: 0.7086, 0.7068, 0.7046, 0.7077
      kappa=1.0: 0.7091, 0.7094, 0.7096, 0.7140
    No-lag, honeycomb (gap by epsilon; ON mean V by epsilon):
      kappa=0.8: gap 0.0063, 0.0106, 0.0214, 0.0334;
                 ON 0.8874, 0.8957, 0.9067, 0.9150
      kappa=1.0: gap 0.0077, 0.0130, 0.0261, 0.0404;
                 ON 0.8888, 0.8981, 0.9113, 0.9220
    No-lag, square (gap by epsilon; ON mean V by epsilon):
      kappa=0.8: gap 0.0047, 0.0147, 0.0352, 0.0687;
                 ON 0.7108, 0.7093, 0.7147, 0.7300
      kappa=1.0: gap 0.0055, 0.0177, 0.0425, 0.0838;
                 ON 0.7116, 0.7123, 0.7221, 0.7451
    kappa=0 wiring (seed 99): lagged ON(kappa=0) visibility list
      equals OFF exactly, and no-lag ON(kappa=0) equals OFF
      exactly, on both lattices.

Disclosure: the pilot ALREADY points against the strict
lag-plus-gating hypothesis in claim (9) — the no-lag ON mean V
sits above the design value on both lattices (honeycomb
+0.0384 at epsilon = 0.6, kappa = 0.8; square +0.0218), and
above the lagged ON mean V. The pilot is one seed; the frozen
run below is the confirmatory test of that hypothesis, and a
FAIL there is recorded as a falsification, not relabelled. The
bars below were set from the analytic derivations and the pilot
directions with wide margins (every directional bar is at most
half the pilot difference it guards), not tuned to the pilot
numbers. No frozen-seed or repeat-seed value was printed or
seen before the bars below were frozen.

### Claims (7)–(10), directions, bars

### (7) Gain sweep (lagged, threshold 0.85, sigma = 0.1)
Direction: the controller gap grows with kappa, up to the
stale-noise limit; the honeycomb ON mean V rises with kappa
and sits furthest above design at kappa = 1.0; the square gap
at epsilon = 0 stays near zero at every kappa. Bars, on the
epsilon grid {0, 0.2, 0.4, 0.6}, kappa in {0.5, 0.8, 1.0}:
(a) gap(epsilon = 0.6) >= 0.01 (honeycomb) and >= 0.02 (square)
at every kappa (pilot minima 0.0186 / 0.0398);
(b) gap(epsilon = 0.6) strictly increasing in kappa on both
lattices: honeycomb differences >= 0.001 (0.5 -> 0.8) and
>= 0.0005 (0.8 -> 1.0) (pilot 0.0034 / 0.0011); square
differences >= 0.002 each step (pilot 0.0066 / 0.0063);
(c) honeycomb ON mean V at epsilon = 0.6 exceeds the design
value 0.8766 by >= 0.01 at every kappa (pilot exceedances
0.0236 / 0.0270 / 0.0280), and ON(1.0) > ON(0.8) > ON(0.5)
strictly (pilot 0.9046 / 0.9036 / 0.9002);
(d) square gap at epsilon = 0 stays near zero: |gap| <= 0.01
at every kappa (pilot 0.0015 / 0.0025 / 0.0030 — note the
pilot sign is slightly positive, unlike the frozen v0.1.0
value -0.0014 at kappa = 0.8, so the bar is a band around
zero, not a sign claim);
(e) kappa = 0 wiring: ON(kappa = 0) visibility list equals OFF
exactly (mean V difference 0.0), on both lattices, lagged and
no-lag.

### (8) No-lag tracks better (kappa = 0.8 and 1.0)
Direction: removing the lag improves tracking, because the
correction uses the current error instead of a stale one.
Bars, at epsilon = 0.6, sigma = 0.1: gap(no-lag) - gap(lagged)
>= 0.005 (honeycomb) and >= 0.01 (square), at kappa = 0.8 and
at kappa = 1.0 (pilot kappa = 0.8: 0.0114 / 0.0223; kappa = 1.0:
0.0173 / 0.0311). The same difference is the ON mean V
difference (OFF is shared), so it is reported both ways and
barred once.

### (9) Strict lag-plus-gating hypothesis — FALSIFICATION TEST
Direction (the hypothesis as stated in v0.1.0): removing the
lag removes the exceedance — the no-lag ON mean V should sit at
or below the design value. Bars, kappa = 0.8, sigma = 0.1:
honeycomb no-lag ON mean V <= design 0.8766 + 0.002 at epsilon
= 0.4 and epsilon = 0.6; square no-lag ON mean V <= design
0.7082 + 0.002 at epsilon = 0.6. The pilot already points to
FAILURE of this claim (see disclosure above); the frozen run is
the confirmatory test. If it fails, the lag-plus-gating
hypothesis as stated is FALSIFIED, and claim (10) states the
corrected mechanism. The bar is NOT moved to fit the result.

### (10) Corrected mechanism — gating, not lag, makes the exceedance
Direction: the exceedance comes from gating (acting only on the
low tail, present in both variants); the lag dampens it (stale
corrections are less effective than current ones). Bars,
sigma = 0.1: (a) on the SQUARE at epsilon = 0.6, kappa = 0.8:
the lagged controller does NOT exceed design (ON_lagged -
design <= 0.002; pilot -0.0005) while the no-lag controller
DOES (ON_nolag - design >= 0.01; pilot +0.0218) — removing the
lag CREATES an exceedance where the lagged controller had none;
(b) on the HONEYCOMB at epsilon = 0.6, the no-lag exceedance is
larger than the lagged exceedance: (ON_nolag - design) -
(ON_lagged - design) >= 0.005 at kappa = 0.8 and at kappa = 1.0
(pilot 0.0114 / 0.0173). Note: the honeycomb half of (10) is
claim (8) restated against the design reference, not an
independent measurement — the same arithmetic, reported once
against OFF and once against design.

## Robustness to be reported (v0.1.1)

- Distance from each measured value to its nearest bar.
- Second-seed repeat of the headline comparisons (gain sweep
  gaps by kappa, lagged vs no-lag gaps) on seeds
  {43, 8, 1235, 2027, 2719}: report mean and spread against the
  frozen-seed run.
- One swept row recomputed by hand (deterministic correction
  case at kappa = 0.5: V_corrected = 0.8137; at kappa = 1.0:
  V_corrected = design 0.8766 exactly) and compared with the
  helper output.
- Sweep-wiring check: the kappa sweep helper at kappa = 0.8,
  lagged, must equal the v0.1.0 point estimate (claim (3) gaps)
  exactly — asserted in a test.
- Baseline check: the v0.1.0 default (kappa = 0.8, lagged)
  reproduces the v0.1.0 numbers exactly — asserted in a test.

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

## v0.1.2 addendum — drive-frequency sweep and phase-noise sweep

Written BEFORE the v0.1.2 final run. The v0.1.0 and v0.1.1 text
above is untouched; claims (1)–(10), their bars and their
results stand. No new-quantity code has been run on the frozen
seeds {42, 7, 1234, 2026, 2718} or the repeat seeds
{43, 8, 1235, 2027, 2719} before this addendum was written; the
pilot below used seed 99 only.

### Model additions (fixed)

Drive frequency: the drive modes are now a parameter. `run_loop`
and `run_loop_nolag` take `modes=None` (the default slow mode,
period 500 — the v0.1.0/v0.1.1 behaviour, unchanged and asserted
in a test). `stars.modes_for_period(period)` returns the
single-mode set ((1.0, 1/period, 0.0)): same amplitude (1.0) and
phase (0.0) as the default mode, so a period sweep changes ONLY
the drive frequency, never its strength. The sweep grid is
PERIODS = (500, 100, 25, 12) steps, at the headline drive
epsilon = 0.6 and gain kappa = 0.8, sigma = 0.1 unless the
sigma sweep says otherwise.

`stars.max_step_change(epsilon, modes)` is the exact largest
change of the drive phase between adjacent steps: for one sine
mode of frequency f it is epsilon * 2 * sin(pi * f). At
epsilon = 0.6 that is 0.0075 rad/step at period 500, 0.0377 at
period 100, 0.1504 at period 25, and 0.3106 at period 12. The
relative-phase noise has standard deviation sqrt(2) * sigma
(0.1414 at sigma = 0.1, 0.4243 at sigma = 0.3), so the sweep
spans the crossover where the drive's per-step change goes from
far below the noise scale (period 500) to above it (period 12).
Every period in the grid is meaningful: the drive keeps the same
amplitude, period 12 still spans 33 full cycles inside the
400-step run, and a lag-1 correction at period 12 is stale by
1/12 of a drive cycle.

Sigma sweep: SIGMAS = (0.05, 0.1, 0.2, 0.3), at period 500,
epsilon = 0.6, kappa = 0.8. The quantity of interest is the
no-lag advantage (gap(no-lag) - gap(lagged)) as a function of
sigma, on both lattices.

### Analytic derivations (re-derived from the model, no disorder)

Why the collapse prediction is suspect — the sign argument.
Visibility as a function of the relative-phase error e is
V(e) = |m1 + m2 * exp(i * (design + e))| / (m1 + m2). Its slope
at e = 0 is proportional to -sin(design): on the honeycomb
(design -pi/3) the slope is positive (V rises with e, about
+0.23/rad); on the square (design pi/2) the slope is negative
(V falls with e). The controller acts exactly when the measured
V falls below threshold — which, near the design phase, means
the measured error has the sign that lowers V (negative on the
honeycomb, positive on the square). The lagged correction then
shifts the NEXT step's phase by -kappa times that measured
error: upward on the honeycomb, downward on the square — in
both cases in the direction that RAISES V. That sign is set by
the trigger, not by tracking: it survives any amount of
staleness, as long as the current error stays inside the
monotone region around the design phase. The lagged controller
is therefore, to first order, a gated sign-rectifier, not a
drive tracker: its gap should NOT collapse at fast drive, and
the no-lag advantage (the value of matching the CURRENT
magnitude, not just the sign) should NOT grow strongly with
frequency. The pilot below tests these directions on seed 99;
the frozen run decides them.

Phase-coverage confound, disclosed before the run. A 400-step
run at period 500 covers only 0.8 of a drive cycle, starting at
phase 0, so the sampled drive does NOT average to zero: its mean
over t = 0..399 is +0.1387 (unit amplitude), i.e. a mean drive
error of +0.083 rad at epsilon = 0.6, while at period 12 the
sampled mean is +0.0059 (33 full cycles). That mean error raises
the honeycomb OFF mean V (positive slope) and lowers the square
OFF mean V (negative slope) at period 500 relative to the fast
periods. Cross-period comparisons of the GAP therefore mix
controller tracking with drive phase coverage, and claim (14)
is barred on the gap at period 12 and on the lagged ON mean V,
not on gap differences across periods. A cleaner design (run
lengths covering whole cycles at every period) is left to the
next experiment.

### Pilot (seed 99 only)

Pilot seed: 99, as in v0.1.0/v0.1.1. The pilot was used ONLY to
check directions, on seed 99. Pilot values on seed 99
(epsilon = 0.6, kappa = 0.8, sigma = 0.1 unless stated):

    Period sweep, honeycomb (OFF mean V; lagged gap; no-lag gap;
    no-lag minus lagged):
      period 500: OFF 0.8816; lag +0.0220; nolag +0.0334; diff +0.0114
      period 100: OFF 0.8653; lag +0.0259; nolag +0.0406; diff +0.0147
      period  25: OFF 0.8645; lag +0.0273; nolag +0.0409; diff +0.0136
      period  12: OFF 0.8660; lag +0.0260; nolag +0.0400; diff +0.0140
    Period sweep, square:
      period 500: OFF 0.6613; lag +0.0464; nolag +0.0687; diff +0.0223
      period 100: OFF 0.6913; lag +0.0178; nolag +0.0455; diff +0.0277
      period  25: OFF 0.6908; lag +0.0208; nolag +0.0461; diff +0.0252
      period  12: OFF 0.6902; lag +0.0223; nolag +0.0471; diff +0.0247
    Sigma sweep at period 500, no-lag minus lagged gap:
      honeycomb: sigma 0.05 +0.0119, 0.1 +0.0114, 0.2 +0.0121,
        0.3 +0.0167
      square: sigma 0.05 +0.0261, 0.1 +0.0223, 0.2 +0.0159,
        0.3 +0.0164
    Sigma sweep at period 12, no-lag minus lagged gap (extra
    direction check, not a claim): honeycomb +0.0114, +0.0140,
      +0.0154, +0.0209; square +0.0281, +0.0247, +0.0167, +0.0160
      across sigma 0.05, 0.1, 0.2, 0.3 — the same pattern as at
      period 500, no rescue for the growth hypothesis.
    Lagged gaps grow with sigma on both lattices (period 500):
      honeycomb +0.0211, +0.0220, +0.0252, +0.0277;
      square +0.0398, +0.0464, +0.0610, +0.0725. Both variants
      gain from a larger low tail to rectify; the DIFFERENCE is
      what claim (13) tests.

Disclosure: the pilot ALREADY points against the task's primary
prediction — the lagged gap does NOT collapse at fast drive (on
the honeycomb it is LARGER at period 12 than at period 500,
0.0260 vs 0.0220; on the square it falls by half but stays at
+0.0223, flat across periods 100/25/12) — and against the
secondary prediction (the no-lag advantage does not grow with
sigma: on the square it SHRINKS, 0.0261 -> 0.0164; on the
honeycomb it is flat, 0.0119 -> 0.0167 with a dip at sigma 0.1).
The pilot is one seed; the frozen run below is the
confirmatory test, and FAILs there are recorded as
falsifications, not relabelled — the same posture as claim (9)
in v0.1.1, which was preregistered knowing the pilot pointed to
failure. The bars below were set from the hypotheses under test
and the pilot directions with wide margins (every directional
bar is at most half the pilot value it guards), not tuned to the
pilot numbers. No frozen-seed or repeat-seed value was printed
or seen before the bars below were frozen.

### Claims (11)–(14), directions, bars

### (11) Lagged gap collapses at fast drive — FALSIFICATION TEST
Direction (the prediction under test): the lagged controller
tracks the slow drive but loses the fast one, so its gap should
collapse toward zero at period 12 while the drive keeps the
same amplitude. Bar: |gap_lagged(period 12)| <= 0.005 on BOTH
lattices — a band around zero, not a sign claim (pilot
+0.0260 honeycomb, +0.0223 square). The pilot already points
to FAILURE of this claim (see disclosure above); the frozen run
is the confirmatory test. If it fails, the tracking picture of
the lagged controller is FALSIFIED as stated, and claim (14)
states the corrected mechanism. The bar is NOT moved to fit the
result.

### (12) No-lag gap stays positive; its advantage grows at fast drive
Direction: the no-lag gap stays positive at every period (it
corrects the current error whatever the frequency), and the
no-lag advantage over lagged grows as the period shortens
(because the lagged correction goes stale faster). Bars, at
epsilon = 0.6, kappa = 0.8, sigma = 0.1: (a) gap_nolag >= 0.01
(honeycomb) and >= 0.02 (square) at EVERY period in
(500, 100, 25, 12) (pilot minima 0.0334 / 0.0455); (b)
[gap_nolag - gap_lagged](period 12) >=
[gap_nolag - gap_lagged](period 500) + 0.005 on BOTH lattices
(pilot differences +0.0026 honeycomb, +0.0024 square — below
the bar). Both parts must hold; the pilot points to (a)
passing and (b) failing.

### (13) No-lag advantage grows with phase noise — FALSIFICATION TEST
Direction (the prediction under test): the no-lag advantage
over lagged grows with sigma, since stale noise hurts more
when the noise is larger. Bars, at period 500, epsilon = 0.6,
kappa = 0.8: the advantage is strictly increasing across sigma
= 0.05, 0.1, 0.2, 0.3 on BOTH lattices, AND advantage(0.3) -
advantage(0.05) >= 0.005 on BOTH lattices (pilot honeycomb
+0.0048 with a dip at sigma 0.1; pilot square -0.0097,
decreasing). The pilot already points to FAILURE of this claim;
the frozen run is the confirmatory test. If it fails, the
stale-noise picture of the lag is FALSIFIED as stated: both
variants gain from a larger low tail, and the lagged one gains
nearly as much.

### (14) Corrected mechanism — gating sign-rectification, not tracking
Direction: the lagged controller's gap survives fast drive
because the trigger preserves the error sign (see the analytic
sign argument above): it rectifies the low tail at any
frequency. Bars, at epsilon = 0.6, kappa = 0.8, sigma = 0.1:
(a) gap_lagged(period 12) >= 0.01 on BOTH lattices (pilot
0.0260 / 0.0223); (b) lagged ON mean V at period 12 >= lagged
ON mean V at period 500 - 0.02 on BOTH lattices (pilot honeycomb
0.8920 vs 0.9036, difference -0.0116; square 0.7125 vs 0.7077,
difference +0.0048) — the controller's absolute performance
does not collapse at fast drive. Note: (a) is the negation of
claim (11)'s band, and the pair (11)/(14) is a designed
falsification pair like (9)/(10) in v0.1.1: the frozen run
decides between the tracking picture and the rectification
picture. The phase-coverage confound above is why (b) is barred
on ON mean V rather than on the gap difference across periods.

## Robustness to be reported (v0.1.2)

- Distance from each measured value to its nearest bar.
- Second-seed repeat of the headline comparisons (period sweep
  gaps, sigma sweep advantages) on seeds
  {43, 8, 1235, 2027, 2719}: report mean and spread against the
  frozen-seed run.
- Sweep-wiring check: the period sweep at period 500, kappa 0.8,
  lagged, must equal the v0.1.0 point estimate (claim (3) gap at
  epsilon = 0.6) exactly — asserted in a test; and a run with
  modes_for_period(500) must equal the default-modes run
  exactly.
- Baseline check: the v0.1.1 defaults reproduce the v0.1.1
  numbers exactly — asserted by the existing tests.
