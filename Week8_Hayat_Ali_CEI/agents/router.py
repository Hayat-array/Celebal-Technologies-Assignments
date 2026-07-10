"""
agents/router.py – Conditional query routing logic for the agent pipeline.
Classifies user queries and routes them to the correct tool or RAG module.
"""

from __future__ import annotations
import re
from typing import Literal, Optional

from utils.logger import get_logger

logger = get_logger("agents.router")

RouteType = Literal["calculator", "weather", "search", "keyword", "rag", "general"]

# ─── Rule-based keyword patterns ──────────────────────────────────────────────
PATTERNS: dict[RouteType, list[str]] = {
    "calculator": [
        r"\b(calculat|compute|math|arithmetic|equation|formula|solve)\b",
        r"\b(add|subtract|multiply|divide|sum|product|quotient|remainder)\b",
        r"\b(square root|sqrt|factorial|logarithm|log|sin|cos|tan)\b",
        r"\b(percentage|percent|%)\b",
        r"[\d\s]+[\+\-\*\/\^]+[\d\s]+",   # Expressions like "25 * 4", "100 / 5"
        r"\bwhat is\s+\d+",                # "what is 15 + 20"
        r"\bhow much is\s+\d+",
    ],
    "weather": [
        r"\b(weather|temperature|temp|climate|forecast|rain|sunny|cloudy|humid)\b",
        r"\b(wind|storm|snow|fog|hot|cold|warm|freezing)\b",
        r"\b(weather in|weather at|weather for)\b",
        r"\bwill it rain\b",
        r"\bweather (today|tomorrow|this week)\b",
    ],
    "search": [
        r"\b(search|find|look up|google|latest|recent|news|current)\b",
        r"\b(who is|who was|what is|when did|where is|how does)\b.*\b(today|now|recently|currently)\b",
        r"\b(trending|viral|breaking|update|announcement)\b",
        r"\b(stock price|exchange rate|score|result)\b",
    ],
    "keyword": [
        r"\b(keyword|key phrase|key term|topic|extract|identify keywords)\b",
        r"\b(what are the keywords|find keywords|list keywords)\b",
        r"\b(summarize keywords|keyword extraction|important terms)\b",
    ],
    "rag": [
        r"\b(document|pdf|file|upload|uploaded|from the file|in the document)\b",
        r"\b(according to|based on the|from the context|in the context)\b",
        r"\b(what does the document|what does it say|find in the document)\b",
    ],
}


def rule_based_route(query: str) -> RouteType:
    """
    Classify a query using keyword pattern matching.
    Returns the route category as a string.
    """
    q_lower = query.lower()
    scores: dict[RouteType, int] = {k: 0 for k in PATTERNS}

    for route, patterns_list in PATTERNS.items():
        for pattern in patterns_list:
            if re.search(pattern, q_lower, re.IGNORECASE):
                scores[route] += 1

    # If no patterns matched, default to general
    best_route = max(scores, key=lambda r: scores[r])
    if scores[best_route] == 0:
        return "general"

    logger.info(
        "Routing scores: %s → selected: %s",
        {k: v for k, v in scores.items() if v > 0},
        best_route,
    )
    return best_route


async def llm_route(
    query: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
) -> RouteType:
    """
    Use the LLM to classify the query for higher accuracy.
    Falls back to rule_based_route if LLM call fails.
    """
    try:
        from llm.model import get_llm
        from llm.prompt import ROUTER_TEMPLATE

        llm = get_llm(provider=provider, model=model, temperature=temperature)
        messages = ROUTER_TEMPLATE.format_messages(query=query)
        response = llm.invoke(messages)
        route = response.content.strip().lower()

        # Validate route
        valid_routes = {"calculator", "weather", "search", "keyword", "rag", "general"}
        if route in valid_routes:
            logger.info("LLM router selected: %s for query: '%s…'", route, query[:40])
            return route  # type: ignore
        else:
            logger.warning("LLM router returned invalid route '%s', falling back", route)
            return rule_based_route(query)

    except Exception as exc:
        logger.warning("LLM routing failed (%s), using rule-based fallback", exc)
        return rule_based_route(query)


def get_route(
    query: str,
    use_llm: bool = False,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
) -> RouteType:
    """
    Get the route for a query.
    Uses rule-based routing by default (fast, no LLM call needed).
    Set use_llm=True for higher accuracy routing.
    """
    if use_llm:
        import asyncio
        try:
            loop = asyncio.get_event_loop()
            return loop.run_until_complete(
                llm_route(query, provider=provider, model=model, temperature=temperature)
            )
        except Exception:
            pass
    return rule_based_route(query)
