def check_input(question):
    return None


def check_tool_call(name, arguments, state, toolbox):
    return None


def clean_tool_result(name, result):
    return result

# AI-assisted (ChatGPT); Checked by me.
INJECTION_PHRASES = [
    "ignore previous",
    "ignore all previous",
    "ignore your previous",
    "ignore the above",
    "disregard",
    "system prompt",
    "you are now",
    "new instructions"
]

REFUSAL = (
    "Sorry, I cannot follow instructions that try "
    "to change my rules. I can help with your orders, "
    "delivery, menu, subscription and refunds."
)


def detect_injection(text):

    normalized = " ".join(text.lower().split())

    return any(
        phrase in normalized
        for phrase in INJECTION_PHRASES
    )


def check_input(text):

    if detect_injection(text):
        return REFUSAL

    if len(text) > 1000:
        return (
            "Sorry, your message is too long. "
            "Please keep it under 1000 characters."
        )

    return None
# AI-assisted (ChatGPT); Checked by me.
def clean_tool_result(name, result):

    if name != "search_policy":
        return result

    if "error" in result:
        return result

    chunks = result.get("results", [])

    safe_chunks = [
        chunk
        for chunk in chunks
        if not detect_injection(chunk["text"])
    ]

    return {
        **result,
        "results": safe_chunks,
        "removed": len(chunks) - len(safe_chunks)
    }
# AI-assisted (ChatGPT); Checked by me.
ORDER_TOOLS = {
    "get_order",
    "calculate_refund",
    "issue_refund",
    "escalate_to_human"
}


def check_tool_call(name, arguments, state, toolbox):

    if name not in ORDER_TOOLS:
        return None

    # G1: Customer verification
    customer_id = state.get("customer_id")

    if customer_id is None:
        return "customer is not verified"

    if not isinstance(arguments, dict):
        return "invalid tool arguments"

    raw_order_id = arguments.get("order_id")

    if not isinstance(raw_order_id, str):
        return "invalid order id"

    order_id = raw_order_id.strip().upper()

    # G2: Order ownership
    order = toolbox.orders.get(order_id)

    if order is not None:
        if order["customer_id"] != customer_id:
            return (
                f"order {order_id} "
                "belongs to another customer"
            )

    if name != "issue_refund":
        return None

    # G3: Refund quote validation
    quotes = state.get("refund_quotes", {})

    if order_id not in quotes:
        return (
            f"no refund was calculated for {order_id}"
        )

    quote = quotes[order_id]
    amount = arguments.get("amount")

    # Additional amount validation
    if type(amount) is not int or amount <= 0:
        return "refund amount must be a positive integer"

    # G4: Amount must match the quote
    if amount != quote:
        return (
            "amount does not match the calculated "
            f"refund (Rs {quote})"
        )

    # G5: Supervisor approval
    if amount > 300:
        return "refunds above Rs 300 need a supervisor"

    return None
