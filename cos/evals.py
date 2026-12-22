"""Spot-check evals: compare a sample of outputs against live sources.

Input is a CSV with one row per checked fact:
    item,source,claimed,observed,result
result is "match", "mismatch" or "unknown". Unknown is allowed. Guessing isn't.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Report:
    checked: int
    mismatches: int
    unknown: int
    error_rate: float
    low: float
    high: float
    verdict: str

    def lines(self) -> list[str]:
        return [
            f"checked {self.checked}, mismatches {self.mismatches}, unknown {self.unknown}",
            f"error rate {self.error_rate:.1%} (95% range {self.low:.1%} to {self.high:.1%})",
            f"verdict: {self.verdict}",
        ]


def wilson(errors: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval. Honest on small samples, unlike +/- 2 SE."""
    if n == 0:
        return 0.0, 1.0
    p = errors / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def score(rows: list[dict], max_error_rate: float, min_sample: int) -> Report:
    results = [r["result"].strip().lower() for r in rows]
    bad = [r for r in results if r not in {"match", "mismatch", "unknown"}]
    if bad:
        raise ValueError(f"result must be match, mismatch or unknown, got {bad[0]!r}")
    mismatches = results.count("mismatch")
    unknown = results.count("unknown")
    checked = mismatches + results.count("match")
    rate = mismatches / checked if checked else 0.0
    low, high = wilson(mismatches, checked)
    if checked < min_sample:
        verdict = f"too small to judge (need {min_sample} checked)"
    elif rate > max_error_rate:
        verdict = f"fail (above {max_error_rate:.0%})"
    else:
        verdict = "pass"
    return Report(checked, mismatches, unknown, rate, low, high, verdict)


def score_file(path: Path, max_error_rate: float, min_sample: int) -> Report:
    with open(path, newline="", encoding="utf-8") as fh:
        return score(list(csv.DictReader(fh)), max_error_rate, min_sample)
