# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the measured claims: python -m human_quantum_controller."""

from .lab import (evaluate_all, repeat_headline, repeat_headline_freq,
                  repeat_headline_gain, repeat_headline_sigma, report)


def main():
    results = evaluate_all()
    print(report(results, repeat_headline(),
                 repeat_headline_gain(), repeat_headline_freq(),
                 repeat_headline_sigma()))


if __name__ == "__main__":
    main()
