
import streamlit as st


EVENT_LABELS = {
    "user": ("💬", "User Request Received"),
    "llm": ("🧠", "LLM Response Received"),
    "workflow_plan": ("📋", "Workflow Identified"),
    "workflow_decision": ("⚖️", "Business Rule Applied"),
    "tool": ("🔧", "Tool Executed"),
    "blocked": ("🛡️", "Tool Request Blocked"),
    "blocked_input": ("🚫", "Unsafe Input Blocked"),
    "loop_detected": ("🔁", "Execution Loop Detected"),
    "llm_error": ("⚠️", "Provider Error"),
    "refund_reason_corrected": ("🔄", "Refund Reason Corrected"),
    "final": ("🏁", "Final Response Generated")
}


def sanitize_trace(events):
    """Extract safe execution metadata for the frontend."""

    safe_events = []

    for event in events:

        event_type = event.get("type", "unknown")

        safe_event = {
            "type": event_type,
            "step": event.get("step"),
            "name": event.get("name"),
            "stop_reason": event.get("stop_reason"),
            "error_type": event.get("error_type")
        }

        if event_type == "workflow_plan":

            plan = event.get("plan", {})

            safe_event["intent"] = plan.get("intent")
            safe_event["refund_reason"] = plan.get("reason")

        elif event_type == "workflow_decision":

            safe_event["amount"] = event.get("amount")
            safe_event["required_action"] = event.get(
                "required_action"
            )

        elif event_type == "tool":

            result = event.get("result", {})

            if isinstance(result, dict):

                safe_event["success"] = "error" not in result

                if event.get("name") == "calculate_refund":

                    safe_event["refund"] = result.get("refund")

        safe_events.append(safe_event)

    return safe_events


def render_execution_timeline(events):
    """Render safe agent execution events."""

    if not events:

        st.caption("No execution events available.")

        return

    st.markdown("#### Agent Execution Timeline")

    for index, event in enumerate(events, start=1):

        event_type = event.get("type", "unknown")

        icon, label = EVENT_LABELS.get(
            event_type,
            ("📌", "Execution Event")
        )

        with st.container(border=True):

            st.markdown(f"**{index}. {icon} {label}**")

            step = event.get("step")

            if step is not None:

                st.caption(f"Agent step: {step}")

            if event_type == "tool":

                st.code(
                    event.get("name") or "Unknown tool",
                    language=None
                )

                if event.get("success"):

                    st.success("Tool executed successfully")

                else:

                    st.warning("Tool returned an error")

                refund = event.get("refund")

                if refund is not None:

                    st.write(f"Refund amount: ₹{refund}")

            elif event_type == "workflow_plan":

                st.write(
                    "Intent:",
                    event.get("intent") or "Unknown"
                )

                st.write(
                    "Refund reason:",
                    event.get("refund_reason") or "Unknown"
                )

            elif event_type == "workflow_decision":

                amount = event.get("amount")

                action = event.get("required_action")

                if amount is not None:

                    st.write(f"Refund amount: ₹{amount}")

                if action == "escalate_to_human":

                    st.warning(
                        "Supervisor approval required"
                    )

                elif action == "issue_refund":

                    st.success(
                        "Eligible for simulated refund"
                    )

                elif action == "no_refund":

                    st.info("Not eligible for a refund")

            elif event_type in (
                "blocked",
                "blocked_input"
            ):

                st.warning(
                    "Request prevented by security guardrails"
                )

            elif event_type == "llm_error":

                st.error(
                    event.get("error_type")
                    or "Provider execution error"
                )

            elif event_type == "loop_detected":

                st.warning(
                    "Repeated execution stopped"
                )

            elif event_type == "final":

                st.write(
                    "Stop reason:",
                    event.get("stop_reason") or "Unknown"
                )
