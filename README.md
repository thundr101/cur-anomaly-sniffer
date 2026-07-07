# CUR Anomaly Sniffer

Detect day-over-day and week-over-week AWS spend anomalies from Cost Explorer /
Cost and Usage Report (CUR) data, and ship a digest to Slack or email.

## Why

Cost Explorer shows you *what* you spent. It doesn't proactively tell you
*when something changed*. This tool pulls daily cost data per service/account,
runs a rolling z-score / moving-average check, and flags outliers before they
show up as a surprise on the monthly bill.

## Features

- Pulls daily unblended cost via `GetCostAndUsage` (Cost Explorer API)
- Rolling window anomaly detection (z-score, configurable threshold)
- Per-service and per-linked-account breakdown
- Markdown, Slack webhook, or SES email digest output
- Runs standalone or as a scheduled Lambda / GitHub Actions cron job

## Quickstart

```bash
pip install -e .
cur-anomaly-sniffer scan --days 30 --threshold 2.5 --output markdown
```

## Configuration

Set AWS credentials via standard boto3 resolution (env vars, profile, or IAM
role). Optional `.env`:

```
AWS_PROFILE=your-profile
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
ANOMALY_THRESHOLD=2.5
LOOKBACK_DAYS=30
```

## Architecture

```
src/cur_anomaly_sniffer/
├── aws_client.py    # Cost Explorer API wrapper
├── anomaly.py        # z-score / rolling stats detection logic
├── report.py          # renders markdown/Slack/email digest
└── cli.py            # entrypoint (argparse)
```

## Roadmap

- [ ] Support CUR 2.0 Parquet ingestion via Athena for finer-grained tag analysis
- [ ] Add Savings Plan coverage delta as a contributing anomaly factor
- [ ] Publish as a Lambda-ready container image

## License

MIT — see [LICENSE](LICENSE).
