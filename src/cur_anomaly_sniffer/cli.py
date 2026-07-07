"""Command-line entrypoint: `cur-anomaly-sniffer scan ...`"""
from __future__ import annotations

import argparse
import os
import sys

from cur_anomaly_sniffer.anomaly import detect_anomalies
from cur_anomaly_sniffer.aws_client import get_daily_costs
from cur_anomaly_sniffer.report import render_markdown, send_to_slack


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cur-anomaly-sniffer")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Scan recent cost data for anomalies")
    scan.add_argument("--days", type=int, default=30, help="Lookback window in days")
    scan.add_argument("--threshold", type=float, default=2.5, help="Z-score threshold")
    scan.add_argument("--profile", type=str, default=None, help="AWS profile name")
    scan.add_argument(
        "--output",
        choices=["markdown", "slack"],
        default="markdown",
        help="Where to send the digest",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        records = get_daily_costs(days=args.days, profile=args.profile)
        anomalies = detect_anomalies(records, threshold=args.threshold)
        digest = render_markdown(anomalies)

        if args.output == "slack":
            webhook = os.environ.get("SLACK_WEBHOOK_URL")
            if not webhook:
                print("SLACK_WEBHOOK_URL not set", file=sys.stderr)
                return 1
            send_to_slack(webhook, digest)
        else:
            print(digest)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
