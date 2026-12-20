import os
import time

import streamlit as st

from agent import Agent
from model_factory import create_llm
from tools import Toolbox
from ui_utils import sanitize_trace, render_execution_timeline
from dashboard import render_refund_dashboard
from performance_dashboard import render_performance_dashboard

# Page configuration
st.set_page_config(
    page_title="Kurinji AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #0d1117;
    color: #e6edf3;
}

[data-testid="stSidebar"] {
    background-color: #161b22;
}

[data-testid="stMetric"] {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stChatMessage"] {
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 10px;
}

h1, h2, h3 {
    color: #58a6ff;
}
</style>
""", unsafe_allow_html=True)


# Provider configuration
DEPLOYMENT_MODE = os.getenv(
    "DEPLOYMENT_MODE", "local"
).strip().lower()

PROVIDERS = {
    "RuleLLM - Lightweight": "rule"
}

if DEPLOYMENT_MODE != "cloud":
    PROVIDERS["Gemini - Cloud AI"] = "gemini"
    PROVIDERS["Qwen - Local AI"] = "ollama"


# Sidebar
with st.sidebar:

    st.title("🤖 Kurinji AI")
    st.caption("Agent Control Panel")

    st.divider()

    selected_provider = st.selectbox(
        "Select AI Provider",
        list(PROVIDERS.keys())
    )

    provider = PROVIDERS[selected_provider]

    customer_id = st.text_input(
        "Demo Customer ID",
        value="C106"
    ).strip().upper()

    st.success("🛡️ Guardrails Enabled")

    st.caption(
        "Customer IDs are simulated identifiers, "
        "not real authentication."
    )

    st.divider()

    reset_chat = st.button(
        "🔄 Reset Conversation",
        use_container_width=True
    )

    st.divider()

    st.subheader("Available Tools")

    st.write("📦 Order Tracking")
    st.write("📍 Pincode Verification")
    st.write("📚 Policy Retrieval")
    st.write("🧮 Refund Calculation")
    st.write("💳 Simulated Refund")
    st.write("👨‍💼 Human Escalation")

    st.divider()

    st.caption("Kurinji AI | Agentic AI Project")


# Session configuration
config = (provider, customer_id)

if (
    "agent" not in st.session_state
    or st.session_state.get("agent_config") != config
    or reset_chat
):

    st.session_state.pop("agent", None)

    st.session_state.messages = []
    st.session_state.response_times = []
    st.session_state.tool_count = 0

    try:

        llm = create_llm(provider=provider)

        st.session_state.agent = Agent(
            llm=llm,
            toolbox=Toolbox(),
            customer_id=customer_id or None,
            max_steps=6,
            use_guardrails=True
        )

        st.session_state.agent_config = config

    except Exception:

        st.error(
            "Unable to initialize the selected provider. "
            "Check your API configuration or local model."
        )

        st.stop()


# Main header
st.title("🌸 Kurinji AI")

st.caption(
    "Intelligent Customer Support Agent | "
    "Multi-LLM | RAG | Agentic Workflows"
)

st.info(
    "Demo environment: all customer records, "
    "refunds and escalations are simulated."
)

with st.expander("💳 Refund & Escalation Dashboard"):

    render_refund_dashboard(
        st.session_state.agent.trace
    )
    with st.expander("📊 AI Performance Dashboard"):

        render_performance_dashboard(
            provider,
            st.session_state.response_times,
            st.session_state.messages
        )

# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("AI Providers", len(PROVIDERS))

with col2:
    st.metric("Agent Tools", 6)

with col3:
    st.metric(
        "Conversation Turns",
        len(st.session_state.response_times)
    )

with col4:

    times = st.session_state.response_times

    average_latency = (
        sum(times) / len(times)
        if times else 0
    )

    st.metric(
        "Avg. Latency",
        f"{average_latency:.2f}s"
    )


st.divider()

st.subheader("💬 Customer Support Chat")


# Welcome message
if not st.session_state.messages:

    with st.chat_message("assistant"):

        st.markdown(
            """
            Hello! I'm **Kurinji AI**, your intelligent
            customer support assistant.

            I can help you with:

            - Order tracking
            - Delivery availability
            - Refund policies
            - Refund requests
            - Customer support escalation

            How can I assist you today?
            """
        )


# Display previous conversation
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message["role"] == "assistant":

            metadata = message.get("metadata")

            if metadata:

                with st.expander("⚙️ Agent Execution"):

                    st.write(
                        "Provider:",
                        metadata["provider"]
                    )

                    st.write(
                        "Response time:",
                        f"{metadata['latency']:.2f}s"
                    )

                    st.write(
                        "Steps:",
                        metadata["steps"]
                    )

                    st.write(
                        "Stop reason:",
                        metadata["stop_reason"]
                    )

                    st.write(
                        "Tools:",
                        ", ".join(metadata["tools"])
                        or "No tools required"
                    )
                    st.divider()

                    render_execution_timeline(
                        metadata.get("events", [])
                    )

# User input
prompt = st.chat_input(
    "Ask about your order, refund or delivery..."
)


if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.spinner("Kurinji AI is processing your request..."):

        start_time = time.perf_counter()

        trace_start = len(st.session_state.agent.trace)
        turn_events = []

        try:

            result = st.session_state.agent.ask(prompt)
            turn_events = sanitize_trace(
                st.session_state.agent.trace[trace_start:]
            )

        except Exception:

            result = {
                "answer": (
                    "An unexpected error occurred. "
                    "Please reset the conversation "
                    "before trying again."
                ),
                "steps": 0,
                "stop_reason": "application_error",
                "tools_used": []
            }

            st.session_state.pop("agent", None)

        latency = time.perf_counter() - start_time

    st.session_state.response_times.append(latency)

    st.session_state.tool_count += len(
        result["tools_used"]
    )

    st.session_state.messages.append({

        "role": "assistant",

        "content": result["answer"],

        "metadata": {

            "provider": provider,

            "latency": latency,

            "steps": result["steps"],

            "stop_reason": result["stop_reason"],

            "tools": result["tools_used"],
            "events": turn_events

        }
    })

    if result["stop_reason"] == "application_error":
        st.error(result["answer"])
        st.stop()

    st.rerun()
