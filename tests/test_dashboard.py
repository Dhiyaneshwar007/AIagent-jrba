
from dashboard import collect_refund_activity

from performance_dashboard import BENCHMARK_RESULTS


def test_empty_trace():

    transactions, blocked = collect_refund_activity([])

    assert transactions == []
    assert blocked == 0


def test_successful_refund():

    trace = [
        {
            "type": "tool",
            "name": "issue_refund",
            "turn": 1,
            "arguments": {
                "order_id": "KTS1013",
                "amount": 55
            },
            "result": {
                "refund_id": "RF-KTS1013"
            }
        }
    ]

    transactions, blocked = collect_refund_activity(trace)

    assert len(transactions) == 1

    assert transactions[0]["Amount"] == 55

    assert transactions[0]["Action"] == "Refund"

    assert blocked == 0


def test_supervisor_escalation():

    trace = [
        {
            "type": "tool",
            "name": "calculate_refund",
            "turn": 1,
            "arguments": {
                "order_id": "KTS1004"
            },
            "result": {
                "order_id": "KTS1004",
                "refund": 375
            }
        },
        {
            "type": "tool",
            "name": "escalate_to_human",
            "turn": 1,
            "arguments": {
                "order_id": "KTS1004"
            },
            "result": {
                "escalation_id": "ESC-001"
            }
        }
    ]

    transactions, blocked = collect_refund_activity(trace)

    assert len(transactions) == 1

    assert transactions[0]["Amount"] == 375

    assert transactions[0]["Action"] == "Escalation"

    assert blocked == 0


def test_blocked_events():

    trace = [
        {"type": "blocked_input"},
        {"type": "blocked"}
    ]

    transactions, blocked = collect_refund_activity(trace)

    assert transactions == []
    assert blocked == 2


def test_failed_refund_not_recorded():

    trace = [
        {
            "type": "tool",
            "name": "issue_refund",
            "arguments": {
                "order_id": "KTS1013",
                "amount": 55
            },
            "result": {
                "error": "Duplicate refund"
            }
        }
    ]

    transactions, blocked = collect_refund_activity(trace)

    assert transactions == []
    assert blocked == 1


def test_benchmark_provider_count():

    assert len(BENCHMARK_RESULTS) == 3


def test_benchmark_total_executions():

    assert sum(
        row["Total"]
        for row in BENCHMARK_RESULTS
    ) == 24


def test_benchmark_passed_executions():

    assert sum(
        row["Passed"]
        for row in BENCHMARK_RESULTS
    ) == 23


def test_benchmark_pass_rate():

    passed = sum(
        row["Passed"]
        for row in BENCHMARK_RESULTS
    )

    total = sum(
        row["Total"]
        for row in BENCHMARK_RESULTS
    )

    assert round(
        passed / total * 100, 2
    ) == 95.83
