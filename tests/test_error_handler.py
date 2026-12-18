
from urllib.error import URLError, HTTPError

from agent import Agent
from tools import Toolbox
from error_handler import (
    classify_llm_error,
    get_error_message
)


def test_timeout_classification():
    assert classify_llm_error(
        TimeoutError()
    ) == "timeout"


def test_connection_classification():
    assert classify_llm_error(
        URLError("Connection refused")
    ) == "connection_error"


def test_rate_limit_classification():
    error = HTTPError(
        "http://localhost",
        429,
        "Too many requests",
        None,
        None
    )

    assert classify_llm_error(error) == "rate_limit"


def test_authentication_classification():
    error = HTTPError(
        "http://localhost",
        401,
        "Unauthorized",
        None,
        None
    )

    assert classify_llm_error(
        error
    ) == "authentication_error"


def test_invalid_response_classification():
    assert classify_llm_error(
        ValueError()
    ) == "invalid_response"


def test_unknown_error_classification():
    assert classify_llm_error(
        RuntimeError()
    ) == "provider_error"


def test_customer_error_message():
    message = get_error_message("timeout")

    assert "try again" in message.lower()


class TimeoutLLM:

    def chat(self, messages, tools=None):
        raise TimeoutError("Simulated timeout")


class InvalidResponseLLM:

    def chat(self, messages, tools=None):
        return None


def test_agent_handles_timeout():
    agent = Agent(
        llm=TimeoutLLM(),
        toolbox=Toolbox(),
        customer_id="C106"
    )

    result = agent.ask("Where is my order KTS1013?")

    assert result["stop_reason"] == "llm_error"
    assert result["tools_used"] == []
    assert "try again" in result["answer"].lower()


def test_agent_handles_invalid_response():
    agent = Agent(
        llm=InvalidResponseLLM(),
        toolbox=Toolbox(),
        customer_id="C106"
    )

    result = agent.ask("Where is my order KTS1013?")

    assert result["stop_reason"] == "llm_error"


def test_agent_error_trace():
    agent = Agent(
        llm=TimeoutLLM(),
        toolbox=Toolbox(),
        customer_id="C106"
    )

    agent.ask("Where is my order KTS1013?")

    errors = [
        event for event in agent.trace
        if event["type"] == "llm_error"
    ]

    assert len(errors) == 1
    assert errors[0]["error_type"] == "timeout"


def test_refund_works_during_llm_failure():
    agent = Agent(
        llm=TimeoutLLM(),
        toolbox=Toolbox(),
        customer_id="C106"
    )

    result = agent.ask(
        "My order KTS1004 had poor food quality. "
        "I want a refund."
    )

    assert result["stop_reason"] == "final"

    assert result["tools_used"] == [
        "calculate_refund",
        "escalate_to_human"
    ]

    assert "375" in result["answer"]
