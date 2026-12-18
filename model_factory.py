import os

from dotenv import load_dotenv
from llm import RuleLLM, OllamaLLM


def create_llm(provider=None, model=None):

    load_dotenv()

    provider = (
        provider or os.getenv("LLM_PROVIDER", "rule")
    ).strip().lower()

    if provider == "rule":

        return RuleLLM()

    elif provider == "gemini":

        from gemini_llm import GeminiLLM

        selected_model = model or os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        return GeminiLLM(model=selected_model)

    elif provider == "ollama":

        selected_model = model or os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:3b"
        )

        return OllamaLLM(model=selected_model)

    else:

        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            "Choose rule, gemini, or ollama."
        )