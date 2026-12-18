from urllib.error import URLError, HTTPError


def classify_llm_error(error):
    """Classify provider failures without exposing secrets."""

    if isinstance(error, TimeoutError):
        return "timeout"

    if isinstance(error, HTTPError):
        if error.code == 429:
            return "rate_limit"

        if error.code in (401, 403):
            return "authentication_error"

        return "api_error"

    if isinstance(error, URLError):
        if isinstance(error.reason, TimeoutError):
            return "timeout"

        return "connection_error"

    if isinstance(error, ConnectionError):
        return "connection_error"

    if isinstance(error, (ValueError, TypeError)):
        return "invalid_response"

    status = getattr(error, "code", None)

    if status == 429:
        return "rate_limit"

    if status in (401, 403):
        return "authentication_error"

    if isinstance(status, int):
        return "api_error"

    return "provider_error"


def get_error_message(error_type):
    """Return a safe customer-facing error message."""

    messages = {
        "timeout": (
            "The AI service is taking too long to respond. "
            "Please try again shortly."
        ),

        "connection_error": (
            "The AI service is temporarily unavailable. "
            "Please try again later."
        ),

        "rate_limit": (
            "The AI service is currently busy. "
            "Please try again shortly."
        ),

        "authentication_error": (
            "The AI service is temporarily unavailable "
            "due to a configuration issue."
        ),

        "api_error": (
            "The AI provider encountered an error. "
            "Please try again later."
        ),

        "invalid_response": (
            "The AI service returned an invalid response. "
            "Please try again."
        ),

        "provider_error": (
            "Something went wrong with the AI service. "
            "Please try again later."
        )
    }

    return messages.get(
        error_type,
        messages["provider_error"]
    )