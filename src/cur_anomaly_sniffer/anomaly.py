"""Rolling z-score anomaly detection over per-service daily cost series.

Deliberately dependency-light (no pandas/numpy) so the CLI installs fast and
runs cleanly inside a minimal Lambda layer if this ever gets deployed there.
"""
from __future__ import annotations

import statistics
from collections import defaultdict
from typing import Any


def group_by_service(records: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        grouped[r["service"]].append(r)
    for series in grouped.values():
        series.sort(key=lambda r: r["date"])
    return grouped


def detect_anomalies(
    records: list[dict[str, Any]],
    threshold: float = 2.5,
    min_history: int = 7,
) -> list[dict[str, Any]]:
    """Flag the most recent day's spend as anomalous per service.

    Uses all-but-the-last-day as the baseline window and z-scores the final
    day's amount against it. Services with fewer than `min_history` days of
    data are skipped (too noisy to score meaningfully).

    TODO: switch to a proper rolling window (e.g. trailing 14 days) once
    lookback > 30 days is supported, rather than "all history vs. last day".
    """
    anomalies: list[dict[str, Any]] = []

    for service, series in group_by_service(records).items():
        if len(series) < min_history + 1:
            continue

        history = series[:-1]
        latest = series[-1]

        amounts = [r["amount"] for r in history]
        mean = statistics.mean(amounts)
        stdev = statistics.pstdev(amounts) or 0.0

        if stdev == 0:
            continue

        z = (latest["amount"] - mean) / stdev

        if abs(z) >= threshold:
            anomalies.append(
                {
                    "service": service,
                    "date": latest["date"],
                    "amount": latest["amount"],
                    "baseline_mean": round(mean, 2),
                    "z_score": round(z, 2),
                }
            )

    anomalies.sort(key=lambda a: abs(a["z_score"]), reverse=True)
    return anomalies
