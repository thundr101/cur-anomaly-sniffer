from cur_anomaly_sniffer.anomaly import detect_anomalies


def _series(service: str, amounts: list[float]) -> list[dict]:
    return [
        {"date": f"2026-06-{i+1:02d}", "service": service, "amount": amt}
        for i, amt in enumerate(amounts)
    ]


def test_flat_spend_has_no_anomaly():
    records = _series("AmazonEC2", [100.0] * 10)
    assert detect_anomalies(records) == []


def test_spike_is_detected():
    records = _series("AmazonEC2", [100.0] * 9 + [500.0])
    anomalies = detect_anomalies(records, threshold=2.0)
    assert len(anomalies) == 1
    assert anomalies[0]["service"] == "AmazonEC2"


def test_short_history_is_skipped():
    records = _series("AWSConfig", [10.0, 500.0])
    assert detect_anomalies(records, min_history=7) == []
