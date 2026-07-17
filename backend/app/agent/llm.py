"""LLM initialization and configuration for the LangGraph agent."""

import os
from dotenv import load_dotenv
from groq import RateLimitError
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
# 8B model has much higher free-tier limits than 70B (500K vs 100K tokens/day).
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
LLM_MODEL_FALLBACK = os.getenv("LLM_MODEL_FALLBACK", "meta-llama/llama-4-scout-17b-16e-instruct")


def get_llm(model: str | None = None, temperature: float = 0) -> ChatGroq:
    """Return a ChatGroq LLM instance."""
    return ChatGroq(
        model=model or LLM_MODEL,
        temperature=temperature,
        groq_api_key=GROQ_API_KEY,
    )


def get_fallback_llm(temperature: float = 0) -> ChatGroq:
    """Return the fallback LLM instance."""
    return get_llm(model=LLM_MODEL_FALLBACK, temperature=temperature)


def _is_rate_limit_error(error: Exception) -> bool:
    if isinstance(error, RateLimitError):
        return True
    message = str(error).lower()
    return "rate limit" in message or "error code: 429" in message


def invoke_with_fallback(messages, *, tools=None):
    """Invoke the LLM, falling back to a second model on Groq rate limits."""
    models = []
    for model in (LLM_MODEL, LLM_MODEL_FALLBACK):
        if model and model not in models:
            models.append(model)

    last_error = None
    for model in models:
        llm = get_llm(model=model)
        if tools is not None:
            llm = llm.bind_tools(tools)
        try:
            return llm.invoke(messages)
        except Exception as error:
            last_error = error
            if not _is_rate_limit_error(error):
                raise
    if last_error:
        raise last_error
    raise RuntimeError("No LLM models configured")
