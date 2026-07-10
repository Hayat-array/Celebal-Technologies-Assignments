"""
llm/model.py – LLM factory that returns the configured chat model.
Supports Groq (Llama 3.3), OpenAI, and Google Gemini.
"""

from __future__ import annotations
from functools import lru_cache
from typing import Optional

from config import config
from utils.logger import get_logger

logger = get_logger("llm.model")


@lru_cache(maxsize=128)
def get_llm(
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None
):
    """
    Return a cached LangChain chat model instance.

    Priority: explicit args → config → fallback to Groq.
    """
    _provider = (provider or config.llm.PROVIDER).lower()
    _model = model or config.llm.MODEL
    _temp = config.llm.TEMPERATURE if temperature is None else temperature

    logger.info("Loading LLM: provider=%s  model=%s  temp=%.2f", _provider, _model, _temp)

    if _provider == "groq":
        from langchain_groq import ChatGroq
        if not config.llm.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is not set. Add it to your .env file. "
                "Get a free key at https://console.groq.com"
            )
        return ChatGroq(
            api_key=config.llm.GROQ_API_KEY,
            model=_model,
            temperature=_temp,
            max_tokens=config.llm.MAX_TOKENS,
        )

    elif _provider == "openai":
        from langchain_openai import ChatOpenAI
        if not config.llm.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in your .env file.")
        return ChatOpenAI(
            api_key=config.llm.OPENAI_API_KEY,
            model=_model or "gpt-4o",
            temperature=_temp,
            max_tokens=config.llm.MAX_TOKENS,
        )

    elif _provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        if not config.llm.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is not set in your .env file.")
        return ChatGoogleGenerativeAI(
            google_api_key=config.llm.GOOGLE_API_KEY,
            model=_model or "gemini-1.5-flash",
            temperature=_temp,
        )

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER '{_provider}'. "
            "Choose from: groq, openai, gemini"
        )


def invoke_llm(
    messages: list,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None
) -> str:
    """
    Convenience wrapper: invoke the LLM and return the text response.

    Parameters
    ----------
    messages : list of LangChain BaseMessage objects
    provider : optional override for provider
    model    : optional override for model
    temperature : optional override for temperature

    Returns
    -------
    str — the assistant's response text
    """
    llm = get_llm(provider=provider, model=model, temperature=temperature)
    response = llm.invoke(messages)
    return response.content if hasattr(response, "content") else str(response)
