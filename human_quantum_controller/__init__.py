# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Human quantum controller: microtubule + stars.

A human controller on Earth observes a wave state — a
superposition on the honeycomb lattice mapped onto a
13-protofilament microtubule cylinder — under phase noise and a
slow stellar-style drive, and acts by a simple rule. Classical
simulation toy, stdlib only. No claim about consciousness, Orch
OR, coherence in a living brain, stars influencing a brain, or a
human controlling quantum states.
"""

from . import controller, human, lab, microtubule, stars
from .controller import deterministic_mirror_case, run_loop, run_null
from .lab import claim_baseline, claim_control, claim_drive, claim_earth, claim_mirror, claim_route, evaluate_all

__all__ = [
    "controller",
    "human",
    "lab",
    "microtubule",
    "stars",
    "deterministic_mirror_case",
    "run_loop",
    "run_null",
    "claim_baseline",
    "claim_control",
    "claim_drive",
    "claim_earth",
    "claim_mirror",
    "claim_route",
    "evaluate_all",
]
