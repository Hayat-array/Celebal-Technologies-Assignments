"""
agents/agent.py – LangGraph stateful directed graph agent pipeline.

Architecture:
  Input → Planner → Router → [Calculator | Weather | Search | Keyword | RAG | General]
       → PromptBuilder → LLM → Validator → [Success → Response] or [Retry → Router]

State flows through a TypedDict shared by all nodes.
"""

from __future__ import annotations
import time
from typing import TypedDict, List, Optional, Annotated

from langgraph.graph import StateGraph, END
from utils.logger import get_logger
from agents.evaluator import AgentEvaluator, evaluate_response_quality

logger = get_logger("agents.agent")


# ─── Agent State ──────────────────────────────────────────────────────────────
class AgentState(TypedDict):
    """Shared state passed between all nodes in the graph."""
    query: str
    session_id: str
    route: str
    plan: str
    context: str           # RAG context or tool result (pre-synthesis)
    tool_name: str         # Which tool was called
    tool_result: str       # Raw tool output
    response: str          # Final formatted response
    trajectory: List[dict] # Step-by-step trace
    retry_count: int
    error: Optional[str]
    metadata: dict         # Extra info (timing, metrics, etc.)
    history: List[dict]    # Conversation history
    llm_provider: Optional[str]
    llm_model: Optional[str]
    llm_temperature: Optional[float]


# ─── Node: Input Validation ───────────────────────────────────────────────────
def node_input(state: AgentState) -> AgentState:
    from utils.helper import sanitize_query
    query = sanitize_query(state["query"])
    logger.info("[INPUT] session=%s query='%s…'", state["session_id"], query[:50])
    state["query"] = query
    state["trajectory"].append({
        "node": "input_validation",
        "status": "success",
        "detail": f"Query validated: {len(query)} chars",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": 1.0,
    })
    return state


# ─── Node: Planner ────────────────────────────────────────────────────────────
def node_planner(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from agents.planner import create_plan, llm_plan
    from agents.router import get_route

    # Route first so planner can use it
    route = get_route(
        state["query"],
        provider=state.get("llm_provider"),
        model=state.get("llm_model"),
        temperature=state.get("llm_temperature"),
    )
    if route == "general" and state.get("llm_provider"):
        plan = llm_plan(
            state["query"],
            route,
            provider=state.get("llm_provider"),
            model=state.get("llm_model"),
            temperature=state.get("llm_temperature"),
        )
    else:
        plan = create_plan(state["query"], route)
    duration = (time.perf_counter() - t0) * 1000

    state["route"] = route
    state["plan"] = plan
    logger.info("[PLANNER] route=%s", route)
    state["trajectory"].append({
        "node": "planner",
        "status": "success",
        "detail": f"Route: {route}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: Calculator Tool ────────────────────────────────────────────────────
def node_calculator(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from tools.calculator import calculator
    import re

    query = state["query"]

    # Translate natural language math words to operators
    nl_map = [
        (r"\bmultiplied by\b", "*"),
        (r"\btimes\b", "*"),
        (r"\bdivided by\b", "/"),
        (r"\bplus\b", "+"),
        (r"\bminus\b", "-"),
        (r"\bsquared\b", "**2"),
        (r"\bcubed\b", "**3"),
        (r"\bto the power of\b", "**"),
    ]
    normalized = query.lower()
    for pattern, op in nl_map:
        normalized = re.sub(pattern, op, normalized)

    # Extract all numeric/operator substrings and pick the one with most digits
    all_matches = re.findall(r"[\d\+\-\*\/\^\.\(\)\s]+", normalized)
    if all_matches:
        # Pick the match containing the most digits (handles "25 * 4" over " ")
        expression = max(all_matches, key=lambda m: sum(c.isdigit() for c in m)).strip()
    else:
        expression = None

    # If we got a math expression with sqrt/log/trig, prefer that
    trig_match = re.search(
        r"(?:sqrt|log|sin|cos|tan|factorial|abs|ceil|floor)\s*\([^)]+\)",
        normalized, re.IGNORECASE
    )
    if trig_match:
        expression = trig_match.group(0).strip()

    # Final fallback: use the original query
    if not expression or not any(c.isdigit() for c in expression):
        expression = query

    result = calculator.invoke({"expression": expression})
    duration = (time.perf_counter() - t0) * 1000

    state["tool_name"] = "Calculator"
    state["tool_result"] = result
    logger.info("[CALCULATOR] expr='%s' result: %s", expression[:40], result[:80])
    state["trajectory"].append({
        "node": "calculator_tool",
        "status": "success" if "❌" not in result else "error",
        "detail": f"expr: {expression[:50]}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: Weather Tool ───────────────────────────────────────────────────────
def node_weather(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from tools.weather import weather
    import re

    query = state["query"]
    # Extract city name — look for patterns like "weather in Mumbai"
    city_match = re.search(
        r"(?:weather in|weather for|weather at|temperature in|weather of)\s+([A-Za-z\s]+?)(?:\?|$|,|\.|today|tomorrow)",
        query, re.IGNORECASE
    )
    if city_match:
        city = city_match.group(1).strip()
    else:
        # Last resort: take the longest capitalized word sequence
        words = [w for w in query.split() if w[0].isupper() and len(w) > 2]
        city = " ".join(words) if words else query.split()[-1]

    result = weather.invoke({"city": city})
    duration = (time.perf_counter() - t0) * 1000

    state["tool_name"] = "Weather"
    state["tool_result"] = result
    logger.info("[WEATHER] city=%s", city)
    state["trajectory"].append({
        "node": "weather_tool",
        "status": "success" if "❌" not in result else "error",
        "detail": f"City: {city}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: Search Tool ────────────────────────────────────────────────────────
def node_search(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from tools.search import search

    result = search.invoke({"query": state["query"]})
    duration = (time.perf_counter() - t0) * 1000

    state["tool_name"] = "Web Search"
    state["tool_result"] = result
    state["trajectory"].append({
        "node": "search_tool",
        "status": "success" if "❌" not in result else "error",
        "detail": f"Query: {state['query'][:50]}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: Keyword Tool ───────────────────────────────────────────────────────
def node_keyword(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from tools.keyword import keyword_extractor

    result = keyword_extractor.invoke({"text": state["query"]})
    duration = (time.perf_counter() - t0) * 1000

    state["tool_name"] = "Keyword Extractor"
    state["tool_result"] = result
    state["trajectory"].append({
        "node": "keyword_tool",
        "status": "success" if "❌" not in result else "error",
        "detail": "Keyword extraction completed",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: RAG Retrieval ──────────────────────────────────────────────────────
def node_rag(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from rag.retriever import retrieve_context, has_knowledge

    if not has_knowledge():
        state["tool_name"] = "RAG"
        state["tool_result"] = ""
        state["context"] = ""
        state["route"] = "general"
        state["trajectory"].append({
            "node": "rag_retrieval",
            "status": "warning",
            "detail": "No documents uploaded — falling back to general LLM",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "duration_ms": 1.0,
        })
        return state

    context = retrieve_context(state["query"])
    duration = (time.perf_counter() - t0) * 1000

    state["tool_name"] = "Document Retrieval"
    state["context"] = context
    state["tool_result"] = context
    state["trajectory"].append({
        "node": "rag_retrieval",
        "status": "success" if context else "warning",
        "detail": f"Retrieved {len(context)} chars of context",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": round(duration, 2),
    })
    return state


# ─── Node: LLM Response Generation ───────────────────────────────────────────
def node_llm(state: AgentState) -> AgentState:
    t0 = time.perf_counter()
    from llm.model import invoke_llm
    from llm.prompt import (
        format_rag_prompt,
        format_tool_synthesis_prompt,
        format_general_prompt,
    )
    from memory.conversation import get_langchain_messages

    route = state["route"]
    query = state["query"]
    session_id = state["session_id"]
    history = get_langchain_messages(session_id)

    try:
        if route == "rag" and state.get("context"):
            messages = format_rag_prompt(query, state["context"], history)
        elif state.get("tool_result") and route in ("calculator", "weather", "search", "keyword"):
            messages = format_tool_synthesis_prompt(
                query, state["tool_name"], state["tool_result"], history
            )
        else:
            messages = format_general_prompt(query, history)

        response = invoke_llm(
            messages,
            provider=state.get("llm_provider"),
            model=state.get("llm_model"),
            temperature=state.get("llm_temperature"),
        )
        duration = (time.perf_counter() - t0) * 1000

        state["response"] = response
        state["error"] = None
        state["trajectory"].append({
            "node": "llm_generation",
            "status": "success",
            "detail": f"Generated {len(response)} chars",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "duration_ms": round(duration, 2),
        })
        logger.info("[LLM] Generated response: %d chars", len(response))

    except Exception as exc:
        duration = (time.perf_counter() - t0) * 1000
        logger.error("[LLM] Generation failed: %s", exc)
        state["error"] = str(exc)
        state["response"] = ""
        state["trajectory"].append({
            "node": "llm_generation",
            "status": "error",
            "detail": str(exc)[:100],
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "duration_ms": round(duration, 2),
        })

    return state


# ─── Node: Validator ──────────────────────────────────────────────────────────
def node_validator(state: AgentState) -> AgentState:
    from agents.evaluator import evaluate_response_quality

    response = state.get("response", "")
    quality = evaluate_response_quality(response, state["query"])

    state["metadata"]["quality"] = quality
    state["trajectory"].append({
        "node": "validator",
        "status": "success" if quality["quality_score"] >= 50 else "warning",
        "detail": f"Quality score: {quality['quality_score']}/100",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": 1.0,
    })
    logger.info("[VALIDATOR] Quality score: %d/100", quality["quality_score"])
    return state


# ─── Node: Retry ──────────────────────────────────────────────────────────────
def node_retry(state: AgentState) -> AgentState:
    from config import config
    state["retry_count"] = state.get("retry_count", 0) + 1
    logger.warning("[RETRY] Attempt %d/%d", state["retry_count"], config.agent.MAX_RETRIES)
    state["trajectory"].append({
        "node": "retry",
        "status": "warning",
        "detail": f"Retry attempt {state['retry_count']}",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ms": 1.0,
    })
    # Reset error for retry
    state["error"] = None
    return state


# ─── Conditional Edges ────────────────────────────────────────────────────────
def route_to_tool(state: AgentState) -> str:
    """After planning, direct to the appropriate tool node."""
    route_map = {
        "calculator": "calculator",
        "weather": "weather",
        "search": "search",
        "keyword": "keyword",
        "rag": "rag",
        "general": "llm",
    }
    return route_map.get(state["route"], "llm")


def should_retry_or_end(state: AgentState) -> str:
    """After validation, decide whether to retry or finalize."""
    from config import config
    quality = state["metadata"].get("quality", {})
    error = state.get("error")
    retry_count = state.get("retry_count", 0)

    if error and retry_count < config.agent.MAX_RETRIES:
        return "retry"
    if quality.get("quality_score", 100) < 30 and retry_count < config.agent.MAX_RETRIES:
        return "retry"
    return "end"


# ─── Graph Builder ────────────────────────────────────────────────────────────
def build_graph() -> StateGraph:
    """Construct and compile the LangGraph agent pipeline."""
    graph = StateGraph(AgentState)

    # Add all nodes
    graph.add_node("input", node_input)
    graph.add_node("planner", node_planner)
    graph.add_node("calculator", node_calculator)
    graph.add_node("weather", node_weather)
    graph.add_node("search", node_search)
    graph.add_node("keyword", node_keyword)
    graph.add_node("rag", node_rag)
    graph.add_node("llm", node_llm)
    graph.add_node("validator", node_validator)
    graph.add_node("retry", node_retry)

    # Entry point
    graph.set_entry_point("input")

    # Linear edges
    graph.add_edge("input", "planner")
    graph.add_edge("calculator", "llm")
    graph.add_edge("weather", "llm")
    graph.add_edge("search", "llm")
    graph.add_edge("keyword", "llm")
    graph.add_edge("rag", "llm")
    graph.add_edge("llm", "validator")
    graph.add_edge("retry", "llm")   # Retry goes back to LLM

    # Conditional: planner → tool selection
    graph.add_conditional_edges(
        "planner",
        route_to_tool,
        {
            "calculator": "calculator",
            "weather": "weather",
            "search": "search",
            "keyword": "keyword",
            "rag": "rag",
            "llm": "llm",
        },
    )

    # Conditional: validator → retry or end
    graph.add_conditional_edges(
        "validator",
        should_retry_or_end,
        {"retry": "retry", "end": END},
    )

    return graph.compile()


# ─── Singleton compiled graph ─────────────────────────────────────────────────
_agent_graph = None


def get_agent():
    """Return the compiled agent graph (lazy singleton)."""
    global _agent_graph
    if _agent_graph is None:
        logger.info("Compiling LangGraph agent pipeline…")
        _agent_graph = build_graph()
        logger.info("Agent pipeline ready")
    return _agent_graph


# ─── Public API ───────────────────────────────────────────────────────────────
def run_agent(
    query: str,
    session_id: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
) -> dict:
    """
    Run the agent pipeline for a user query.

    Parameters
    ----------
    query      : str — the user's message
    session_id : str — unique session identifier for conversation memory

    Returns
    -------
    dict with keys:
        response   : str     — the agent's final response
        trajectory : list    — step-by-step execution trace
        metrics    : dict    — performance metrics
        route      : str     — which tool/path was used
    """
    from memory.conversation import add_message
    from utils.helper import timestamp

    agent = get_agent()

    # Build initial state
    initial_state: AgentState = {
        "query": query,
        "session_id": session_id,
        "route": "general",
        "plan": "",
        "context": "",
        "tool_name": "",
        "tool_result": "",
        "response": "",
        "trajectory": [],
        "retry_count": 0,
        "error": None,
        "metadata": {"start_time": timestamp()},
        "history": [],
        "llm_provider": provider,
        "llm_model": model,
        "llm_temperature": temperature,
    }

    try:
        t0 = time.perf_counter()
        final_state = agent.invoke(initial_state)
        total_ms = (time.perf_counter() - t0) * 1000

        response = final_state.get("response") or "I encountered an issue generating a response. Please try again."
        trajectory = final_state.get("trajectory", [])
        route = final_state.get("route", "general")

        # Save to conversation memory
        add_message(session_id, "user", query)
        add_message(session_id, "assistant", response)

        # Compute metrics
        evaluator = AgentEvaluator()
        quality = evaluate_response_quality(response, query)
        metrics = {
            "total_time_ms": round(total_ms, 2),
            "node_count": len(trajectory),
            "route": route,
            "retry_count": final_state.get("retry_count", 0),
            "quality_score": quality["quality_score"],
            "success": quality["quality_score"] >= 50,
            "task_completion": 1.0 if quality["quality_score"] >= 50 else 0.0,
        }

        # Persist to database
        try:
            from database.mongodb import log_session
            log_session({
                "session_id": session_id,
                "query": query,
                "response": response,
                "route": route,
                "trajectory": trajectory,
                "metrics": metrics,
            })
        except Exception:
            pass  # DB logging is optional

        logger.info(
            "[AGENT] Done | route=%s time=%.0fms quality=%d%%",
            route, total_ms, quality["quality_score"]
        )

        return {
            "response": response,
            "trajectory": trajectory,
            "metrics": metrics,
            "route": route,
            "plan": final_state.get("plan", ""),
            "tool_name": final_state.get("tool_name", ""),
        }

    except Exception as exc:
        logger.error("[AGENT] Pipeline failed: %s", exc, exc_info=True)
        return {
            "response": f"⚠️ Agent pipeline error: {str(exc)}\n\nPlease check your API keys in the `.env` file.",
            "trajectory": initial_state.get("trajectory", []),
            "metrics": {"success": False, "task_completion": 0.0},
            "route": "error",
            "plan": "",
            "tool_name": "",
        }
