
import streamlit as st
import pandas as pd


def collect_refund_activity(trace):
    """Collect successful simulated transactions."""

    transactions = []
    quotes = {}
    blocked_count = 0   

    for event in trace:

        event_type = event.get("type")

        if event_type in ("blocked", "blocked_input"):
            blocked_count += 1

        if event_type != "tool":
            continue

        name = event.get("name")
        result = event.get("result", {})
        arguments = event.get("arguments", {})

        if not isinstance(result, dict):
            continue

        if not isinstance(arguments, dict):
            continue

        if "error" in result:

            if name in (
                "issue_refund",
                "escalate_to_human"
            ):
                blocked_count += 1

            continue

        order_id = result.get(
            "order_id",
            arguments.get("order_id")
        )

        turn = event.get("turn")

        if name == "calculate_refund":

            quotes[(turn, order_id)] = result.get(
                "refund"
            )

        elif name == "issue_refund":

            amount = arguments.get(
                "amount",
                quotes.get((turn, order_id))
            )

            transactions.append({
                "Order ID": order_id,
                "Amount": amount,
                "Action": "Refund",
                "Status": "Issued (simulated)"
            })

        elif name == "escalate_to_human":

            amount = quotes.get((turn, order_id))

            transactions.append({
                "Order ID": order_id,
                "Amount": amount,
                "Action": "Escalation",
                "Status": "Pending approval"
            })

    return transactions, blocked_count


def render_refund_dashboard(trace):
    """Display current-session refund statistics."""

    st.subheader("💳 Refund & Escalation Dashboard")

    st.caption(
        "Current session only. "
        "All transactions are simulated."
    )

    transactions, blocked_count = (
        collect_refund_activity(trace)
    )

    refunds = [
        item for item in transactions
        if item["Action"] == "Refund"
    ]

    escalations = [
        item for item in transactions
        if item["Action"] == "Escalation"
    ]

    total_refunded = sum(
        item["Amount"]
        for item in refunds
        if isinstance(item["Amount"], (int, float))
    )

    pending_amount = sum(
        item["Amount"]
        for item in escalations
        if isinstance(item["Amount"], (int, float))
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Simulated Refunds",
        f"₹{total_refunded:,.2f}"
    )

    col2.metric(
        "Known Pending Approval Amount",
        f"₹{pending_amount:,.2f}"
    )

    col3, col4, col5 = st.columns(3)

    col3.metric(
        "Refunds Issued",
        len(refunds)
    )

    col4.metric(
        "Escalations",
        len(escalations)
    )

    col5.metric(
        "Blocked / Failed Events",
        blocked_count
    )

    st.divider()

    st.markdown("#### Activity Overview")

    activity = pd.DataFrame({
        "Action": [
            "Refunded",
            "Escalated",
            "Blocked / Failed"
        ],
        "Count": [
            len(refunds),
            len(escalations),
            blocked_count
        ]
    })

    st.bar_chart(
        activity,
        x="Action",
        y="Count",
        horizontal=True,
        color="#58a6ff",
        height=250
    )

    st.divider()

    st.markdown("#### Transaction History")

    if not transactions:

        st.info(
            "No refund or escalation activity "
            "in this session."
        )

        return

    dataframe = pd.DataFrame(transactions)

    st.dataframe(
        dataframe,
        hide_index=True,
        use_container_width=True
    )

    if dataframe["Amount"].isna().any():

        st.caption(
            "Some escalation amounts were not "
            "available in the recorded trace."
        )

    st.download_button(
        label="📥 Download Transaction Report",
        data=dataframe.to_csv(index=False),
        file_name="kurinji_transactions.csv",
        mime="text/csv"
    )
