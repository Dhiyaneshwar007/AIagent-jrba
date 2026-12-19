
from ui_utils import sanitize_trace


def test_empty_trace():

    assert sanitize_trace([]) == []


def test_user_content_removed():

    trace = [
        {
            "type": "user",
            "content": "Private customer message"
        }
    ]

    events = sanitize_trace(trace)

    assert len(events) == 1

    assert "content" not in events[0]


def test_tool_arguments_removed():

    trace = [
        {
            "type": "tool",
            "name": "get_order",
            "arguments": {
                "order_id": "KTS1013"
            },
            "result": {
                "phone": "1234567890"
            }
        }
    ]

    events = sanitize_trace(trace)

    assert "arguments" not in events[0]

    assert "result" not in events[0]

    assert events[0]["name"] == "get_order"

    assert "1234567890" not in str(events)


def test_successful_tool_event():

    trace = [
        {
            "type": "tool",
            "name": "calculate_refund",
            "result": {
                "refund": 55
            }
        }
    ]

    events = sanitize_trace(trace)

    assert events[0]["success"] is True

    assert events[0]["refund"] == 55


def test_failed_tool_event():

    trace = [
        {
            "type": "tool",
            "name": "issue_refund",
            "result": {
                "error": "Private error details"
            }
        }
    ]

    events = sanitize_trace(trace)

    assert events[0]["success"] is False

    assert "Private error details" not in str(events)


def test_workflow_decision():

    trace = [
        {
            "type": "workflow_decision",
            "amount": 375,
            "required_action": "escalate_to_human"
        }
    ]

    events = sanitize_trace(trace)

    assert events[0]["amount"] == 375

    assert events[0]["required_action"] == (
        "escalate_to_human"
    )


def test_final_stop_reason():

    trace = [
        {
            "type": "final",
            "answer": "Private response",
            "stop_reason": "final"
        }
    ]

    events = sanitize_trace(trace)

    assert events[0]["stop_reason"] == "final"

    assert "answer" not in events[0]
