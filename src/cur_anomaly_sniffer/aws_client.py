"""Thin wrapper around the Cost Explorer API.

Kept separate from anomaly.py so the detection logic can be unit-tested
against fixture data without touching AWS at all.
"""
from __future__ import annotations

import datetime as dt
from typing import Any

import boto3


def get_daily_costs(
    days: int = 30,
    granularity: str = "DAILY",
    group_by_service: bool = True,
    profile: str | None = None,
) -> list[dict[str, Any]]:
    """Fetch daily unblended cost, optionally grouped by service.

    Returns a list of {"date": "YYYY-MM-DD", "service": str, "amount": float}
    records, flattened for easy DataFrame-free processing downstream.

    TODO: paginate with NextPageToken for lookback windows > ~90 days.
    TODO: add linked-account grouping as an alternative GroupBy dimension.
    """
    session = boto3.Session(profile_name=profile) if profile else boto3.Session()
    ce = session.client("ce")

    end = dt.date.today()
    start = end - dt.timedelta(days=days)

    group_by = (
        [{"Type": "DIMENSION", "Key": "SERVICE"}] if group_by_service else []
    )

    response = ce.get_cost_and_usage(
        TimePeriod={"Start": start.isoformat(), "End": end.isoformat()},
        Granularity=granularity,
        Metrics=["UnblendedCost"],
        GroupBy=group_by,
    )

    records: list[dict[str, Any]] = []
    for period in response.get("ResultsByTime", []):
        date = period["TimePeriod"]["Start"]
        for group in period.get("Groups", [{"Keys": ["Total"], "Metrics": period.get("Total", {})}]):
            service = group["Keys"][0] if group.get("Keys") else "Total"
            amount = float(group["Metrics"]["UnblendedCost"]["Amount"])
            records.append({"date": date, "service": service, "amount": amount})

    return records
