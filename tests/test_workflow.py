import pytest

from workflow import (
    determine_refund_action,
    validate_refund_action
)


def test_zero_refund():
    assert determine_refund_action(0) == "no_refund"


def test_small_refund():
    assert determine_refund_action(55) == "issue_refund"


def test_refund_boundary():
    assert determine_refund_action(300) == "issue_refund"


def test_above_boundary():
    assert determine_refund_action(301) == "escalate_to_human"


def test_large_refund():
    assert determine_refund_action(375) == "escalate_to_human"


def test_negative_refund():
    with pytest.raises(ValueError):
        determine_refund_action(-50)


def test_invalid_refund_type():
    with pytest.raises(ValueError):
        determine_refund_action("55")


def test_boolean_refund():
    with pytest.raises(ValueError):
        determine_refund_action(True)


def test_correct_refund_action():
    result = validate_refund_action(
        55, "issue_refund"
    )
    assert result["valid"] is True


def test_incorrect_refund_action():
    result = validate_refund_action(
        55, "escalate_to_human"
    )
    assert result["valid"] is False


def test_unauthorized_large_refund():
    result = validate_refund_action(
        375, "issue_refund"
    )
    assert result["valid"] is False

from workflow import detect_refund_reason


def test_quality_reason():
    assert detect_refund_reason(
        "My order had poor food quality."
    ) == "quality"


def test_late_reason():
    assert detect_refund_reason(
        "It came very late."
    ) == "late"


def test_wrong_item_reason():
    assert detect_refund_reason(
        "I received the wrong item."
    ) == "wrong_item"


def test_unknown_reason():
    assert detect_refund_reason(
        "I want a refund."
    ) is None


def test_ambiguous_reason():
    assert detect_refund_reason(
        "Poor food quality and late delivery."
    ) is None

from workflow import plan_refund


def test_plan_quality_refund():
    assert plan_refund(
        "My order KTS1004 had poor food quality. "
        "I want a refund."
    ) == {
        "intent": "refund",
        "order_id": "KTS1004",
        "reason": "quality"
    }


def test_plan_refund_with_memory():
    result = plan_refund(
        "It came very late. I want a refund.",
        "KTS1013"
    )

    assert result["order_id"] == "KTS1013"
    assert result["reason"] == "late"


def test_plan_policy_question():
    assert plan_refund(
        "What is your refund policy?"
    ) is None


def test_plan_missing_order():
    assert plan_refund(
        "Poor food quality. I want a refund."
    ) is None


def test_plan_missing_reason():
    assert plan_refund(
        "I want a refund for KTS1004."
    ) is None


def test_plan_ambiguous_reason():
    assert plan_refund(
        "KTS1004 had poor food quality and "
        "late delivery. I want a refund."
    ) is None


def test_plan_negative_request():
    assert plan_refund(
        "KTS1004 had poor food quality. "
        "I don't want a refund."
    ) is None


def test_plan_multiple_orders():
    assert plan_refund(
        "KTS1004 and KTS1013 had poor food quality. "
        "I want a refund."
    ) is None