"""
tools/search.py – Web search tool using DuckDuckGo (no API key needed).
Optionally uses Tavily if TAVILY_API_KEY is set for better results.
"""

from langchain_core.tools import tool
from utils.logger import get_logger
from config import config

logger = get_logger("tools.search")


def _duckduckgo_search(query: str, max_results: int = 5) -> str:
    """Search using DuckDuckGo (free, no API key required)."""
    try:
        from duckduckgo_search import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "href": r.get("href", ""),
                })

        if not results:
            return f"No search results found for: **{query}**"

        formatted = [f"**Web Search Results for:** *{query}*\n"]
        for i, r in enumerate(results, 1):
            formatted.append(
                f"\n**{i}. {r['title']}**\n"
                f"{r['body'][:300]}{'…' if len(r['body']) > 300 else ''}\n"
                f"🔗 {r['href']}"
            )
        return "\n".join(formatted)

    except ImportError:
        return "❌ DuckDuckGo search library not installed. Run: pip install duckduckgo-search"
    except Exception as exc:
        logger.error("DuckDuckGo search error: %s", exc)
        raise exc


def _tavily_search(query: str, max_results: int = 5) -> str:
    """Search using Tavily API (higher quality results)."""
    try:
        import requests
        resp = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": config.tools.TAVILY_API_KEY,
                "query": query,
                "max_results": max_results,
                "search_depth": "basic",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])

        if not results:
            return f"No results found for: **{query}**"

        formatted = [f"**Search Results for:** *{query}*\n"]
        for i, r in enumerate(results, 1):
            formatted.append(
                f"\n**{i}. {r.get('title', 'No title')}**\n"
                f"{r.get('content', '')[:300]}…\n"
                f"🔗 {r.get('url', '')}"
            )
        return "\n".join(formatted)

    except Exception as exc:
        logger.warning("Tavily search failed (%s), falling back to DuckDuckGo", exc)
        return _duckduckgo_search(query, max_results)


@tool
def search(query: str) -> str:
    """
    Search the internet for current information on any topic.

    Use this tool when the user asks about recent news, current events,
    facts that may have changed, people, places, or anything requiring
    up-to-date information from the web.

    Parameters
    ----------
    query : str
        The search query to look up on the internet.
    """
    logger.info("Search tool invoked: %s", query)
    try:
        if config.tools.TAVILY_API_KEY:
            result = _tavily_search(query)
        else:
            result = _duckduckgo_search(query)
        logger.info("Search completed for query: %s", query[:50])
        return result
    except Exception as exc:
        logger.error("Search tool error: %s", exc)
        return f"❌ Search failed: {exc}. Please try a different query."
