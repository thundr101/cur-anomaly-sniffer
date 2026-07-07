"""Render anomaly results as markdown, or push to a Slack webhook."""
from __future__ import annotations

from typing import Any

import requests


def render_markdown(anomalies: list[dict[str, Any]]) -> str:
    if not anomalies:
        return "## CUR Anomaly Sniffer\n\nNo anomalies detected. ✅\n"

    lines = ["## CUR Anomaly Sniffer — Anomalies Detected\n"]
    lines.append("| Service | Date | Amount | Baseline Mean | Z-score |")
    lines.append("|---|---|---|---|---|")
    for a in anomalies:
        lines.append(
            f"| {a['service']} | {a['date']} | ${a['amount']:.2f} | "
            f"${a['baseline_mean']:.2f} | {a['z_score']} |"
        )
    return "\n".join(lines) + "\n"


def send_to_slack(webhook_url: str, markdown: str) -> None:
    """POST the digest to a Slack incoming webhook.

    TODO: chunk the payload if the anomaly table exceeds Slack's block
    text length limits (~3000 chars per block).
    """
    resp = requests.post(webhook_url, json={"text": markdown}, timeout=10)
    resp.raise_for_status()
