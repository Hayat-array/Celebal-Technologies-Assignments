"""
agents/planner.py – Task planning module for the agent pipeline.
Breaks down complex queries into structured execution steps.
"""

from __future__ import annotations
from typing import Optional
from utils.logger import get_logger

logger = get_logger("agents.planner")


def create_plan(query: str, route: str) -> str:
    """
    Generate a structured execution plan based on the query and its route.

    For most queries this is rule-based (fast). For complex queries,
    it optionally uses the LLM for more sophisticated planning.

    Parameters
    ----------
    query : str  — the user's query
    route : str  — the selected route (e.g., "calculator", "rag")

    Returns
    -------
    str — a newline-separated plan string
    """
    plans = {
        "calculator": (
            f"1. Parse the mathematical expression from: '{query}'\n"
            "2. Evaluate the expression using the Calculator tool\n"
            "3. Format and return the result with clear formatting"
        ),
        "weather": (
            "1. Extract the city/location name from the query\n"
            "2. Call the Weather API tool with the extracted city\n"
            "3. Format and present the weather data clearly"
        ),
        "search": (
            f"1. Formulate an optimized search query from: '{query}'\n"
            "2. Execute web search using the Search tool\n"
            "3. Synthesize search results into a coherent answer\n"
            "4. Return a well-structured response with sources"
        ),
        "keyword": (
            "1. Extract the text content from the user's message\n"
            "2. Run keyword extraction using the Keyword Extractor tool\n"
            "3. Present the keywords with relevance scores"
        ),
        "rag": (
            f"1. Formulate an optimized retrieval query from: '{query}'\n"
            "2. Search the document vector store for relevant chunks\n"
            "3. Build a context-enriched prompt with retrieved chunks\n"
            "4. Generate a grounded response citing document sources"
        ),
        "general": (
            f"1. Analyze the user's query: '{query}'\n"
            "2. Draw on conversation history for context\n"
            "3. Generate a helpful, accurate response using the LLM"
        ),
    }

    plan = plans.get(route, plans["general"])
    logger.info("Plan created for route '%s': %d steps", route, plan.count("\n") + 1)
    return plan


def llm_plan(
    query: str,
    route: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
) -> str:
    """
    Use the LLM to generate a more detailed plan for complex queries.
    Falls back to create_plan if LLM call fails.
    """
    try:
        from llm.model import get_llm
        from llm.prompt import PLANNER_TEMPLATE
        from langchain_core.messages import SystemMessage

        llm = get_llm(provider=provider, model=model, temperature=temperature)
        messages = PLANNER_TEMPLATE.format_messages(
            query=f"Query: {query}\nSelected Route: {route}"
        )
        response = llm.invoke(messages)
        plan = response.content.strip()
        logger.info("LLM plan generated for route '%s'", route)
        return plan

    except Exception as exc:
        logger.warning("LLM planning failed (%s), using template plan", exc)
        return create_plan(query, route)
