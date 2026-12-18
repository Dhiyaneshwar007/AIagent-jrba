"""
Deterministic business workflow validation.
"""

REFUND_APPROVAL_LIMIT = 300

import re
def determine_refund_action(amount):
    """Determine the correct refund action."""

    if type(amount) is not int:
        raise ValueError(
            "Refund amount must be an integer."
        )

    if amount < 0:
        raise ValueError(
            "Refund amount cannot be negative."
        )

    if amount == 0:
        return "no_refund"

    if amount <= REFUND_APPROVAL_LIMIT:
        return "issue_refund"

    return "escalate_to_human"


def validate_refund_action(amount, requested_action):
    """Check whether a proposed action follows policy."""

    expected_action = determine_refund_action(amount)

    return {
        "valid": requested_action == expected_action,
        "amount": amount,
        "expected_action": expected_action,
        "requested_action": requested_action
    }

def detect_refund_reason(question):
    """Detect an explicit refund reason from customer text."""

    text = " ".join(question.lower().split())

    reason_keywords = {
        "quality": [
            "poor food quality",
            "poor quality",
            "bad quality",
            "spoiled food",
            "stale food",
            "bad taste"
        ],
        "wrong_item": [
            "wrong item",
            "wrong order",
            "incorrect item",
            "different item"
        ],
        "late": [
            "late delivery",
            "delivered late",
            "very late",
            "delayed delivery",
            "arrived late",
            "came late"
        ]
    }

    matches = [
        reason
        for reason, keywords in reason_keywords.items()
        if any(keyword in text for keyword in keywords)
    ]

    if len(matches) == 1:
        return matches[0]

    return None
def plan_refund(question, last_order_id=None):
    """Plan a narrowly defined, explicit refund request."""

    text = " ".join(question.lower().split())

    request_patterns = [
        r"\bi want a refund\b",
        r"\bi need a refund\b",
        r"\bi would like a refund\b",
        r"\bplease refund\b",
        r"\brequest a refund\b"
    ]

    if not any(
        re.search(pattern, text)
        for pattern in request_patterns
    ):
        return None

    # Avoid automatically planning conditional or
    # explicitly negative requests.
    if re.search(
        r"\b(if|unless|not|never|don't|cancel)\b",
        text
    ):
        return None

    reason = detect_refund_reason(question)

    order_ids = set(
        re.findall(r"\bKTS\d+\b", question.upper())
    )

    if len(order_ids) > 1:
        return None

    order_id = (
        next(iter(order_ids))
        if order_ids
        else last_order_id
    )

    if not order_id or not reason:
        return None

    return {
        "intent": "refund",
        "order_id": order_id,
        "reason": reason
    }