
import streamlit as st
import pandas as pd


BENCHMARK_RESULTS = [
    {
        "Provider": "RuleLLM",
        "Passed": 7,
        "Total": 8,
        "Pass Rate (%)": 87.5,
        "Overall Latency (s)": 0.0009,
        "Agentic Latency (s)": 0.0017
    },
    {
        "Provider": "Gemini",
        "Passed": 8,
        "Total": 8,
        "Pass Rate (%)": 100.0,
        "Overall Latency (s)": 4.4535,
        "Agentic Latency (s)": 8.9069
    },
    {
        "Provider": "Qwen",
        "Passed": 8,
        "Total": 8,
        "Pass Rate (%)": 100.0,
        "Overall Latency (s)": 8.0268,
        "Agentic Latency (s)": 16.0535
    }
]


def render_performance_dashboard(
    provider,
    response_times,
    messages
):
    """Display historical benchmarks and live metrics."""

    st.subheader("AI Performance Dashboard")

    st.markdown("### Historical Benchmark Results")

    st.caption(
        "Recorded results from the project's "
        "previous benchmark run."
    )

    df = pd.DataFrame(BENCHMARK_RESULTS)

    total_tests = int(df["Total"].sum())
    total_passed = int(df["Passed"].sum())

    pass_rate = (
        total_passed / total_tests * 100
        if total_tests else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "AI Providers",
        len(df)
    )

    col2.metric(
        "Benchmark Executions",
        total_tests
    )

    col3.metric(
        "Passed",
        total_passed
    )

    col4.metric(
        "Overall Pass Rate",
        f"{pass_rate:.2f}%"
    )

    st.divider()

    st.markdown("#### Benchmark Pass Rate")

    st.bar_chart(
        df.set_index("Provider")[
            "Pass Rate (%)"
        ]
    )

    st.markdown("#### Average Overall Latency")

    st.bar_chart(
        df.set_index("Provider")[
            "Overall Latency (s)"
        ]
    )

    st.markdown("#### Average Agentic Latency")

    st.bar_chart(
        df.set_index("Provider")[
            "Agentic Latency (s)"
        ]
    )

    st.markdown("#### Detailed Model Comparison")

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        label="Download Benchmark Report",
        data=df.to_csv(index=False),
        file_name="kurinji_benchmark_report.csv",
        mime="text/csv"
    )

    st.info(
        "Benchmark pass rates measure performance "
        "on a small predefined test suite, not "
        "general model accuracy. Latency depends "
        "on hardware, network and model warm-up."
    )

    st.divider()

    st.markdown("### Live Session Performance")

    st.caption(
        f"Currently selected provider: {provider}"
    )

    total_turns = len(response_times)

    average_latency = (
        sum(response_times) / total_turns
        if total_turns else 0
    )

    fastest = (
        min(response_times)
        if response_times else 0
    )

    slowest = (
        max(response_times)
        if response_times else 0
    )

    col5, col6 = st.columns(2)

    col5.metric(
        "Conversation Turns",
        total_turns
    )

    col6.metric(
        "Average Response Time",
        f"{average_latency:.3f}s"
    )

    col7, col8 = st.columns(2)

    col7.metric(
        "Fastest Response",
        f"{fastest:.3f}s"
    )

    col8.metric(
        "Slowest Response",
        f"{slowest:.3f}s"
    )

    if response_times:

        latency_df = pd.DataFrame({
            "Turn": range(
                1, total_turns + 1
            ),
            "Latency (s)": response_times
        })

        st.markdown("#### Response Time Trend")

        st.line_chart(
            latency_df.set_index("Turn")
        )

    else:

        st.info(
            "Send a chat message to generate "
            "live performance statistics."
        )

    st.divider()

    st.markdown("#### Tool Usage Statistics")

    tool_counts = {}
    stop_counts = {}

    for message in messages:

        if message.get("role") != "assistant":
            continue

        metadata = message.get("metadata", {})

        for tool in metadata.get("tools", []):

            tool_counts[tool] = (
                tool_counts.get(tool, 0) + 1
            )

        reason = metadata.get("stop_reason")

        if reason:

            stop_counts[reason] = (
                stop_counts.get(reason, 0) + 1
            )

    if tool_counts:

        tool_df = pd.DataFrame({
            "Tool": list(tool_counts.keys()),
            "Executions": list(tool_counts.values())
        })

        st.bar_chart(
            tool_df.set_index("Tool")
        )

    else:

        st.caption("No tools executed yet.")

    st.markdown("#### Execution Outcomes")

    if stop_counts:

        outcome_df = pd.DataFrame({
            "Stop Reason": list(stop_counts.keys()),
            "Count": list(stop_counts.values())
        })

        st.dataframe(
            outcome_df,
            hide_index=True,
            use_container_width=True
        )

    else:

        st.caption("No execution outcomes yet.")
