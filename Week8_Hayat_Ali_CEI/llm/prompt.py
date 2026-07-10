"""
llm/prompt.py – Prompt templates for the AI Agent system.
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# ─── System Persona ────────────────────────────────────────────────────────────
SYSTEM_PERSONA = """You are Claudex, an advanced intelligent assistant powered by a multi-tool agent pipeline.

You have access to the following tools:
- **Calculator**: Evaluates mathematical expressions
- **Weather**: Retrieves real-time weather information for any city
- **Web Search**: Searches the internet for up-to-date information
- **Keyword Extractor**: Extracts key topics from text
- **Document Retrieval (RAG)**: Answers questions from uploaded documents

Guidelines:
- Be concise, accurate, and helpful
- When using tool results, clearly indicate the source
- Format responses with markdown where it improves readability
- If you're uncertain, say so rather than guessing
- Always be respectful and professional
"""

# ─── RAG Prompt ───────────────────────────────────────────────────────────────
RAG_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PERSONA),
    ("system", """Use the following retrieved context to answer the user's question.
If the context doesn't contain sufficient information, say so clearly.

CONTEXT:
{context}

---
Answer the question based on the context above. Be precise and cite relevant parts."""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{query}"),
])

# ─── General Conversation Prompt ──────────────────────────────────────────────
GENERAL_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PERSONA),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{query}"),
])

# ─── Tool Result Synthesis Prompt ─────────────────────────────────────────────
TOOL_SYNTHESIS_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PERSONA),
    ("system", """A tool has been executed and returned the following result:

Tool Used: {tool_name}
Tool Result:
{tool_result}

Synthesize this result into a clear, helpful response for the user.
Do not just repeat the raw result — explain it in context."""),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{query}"),
])

# ─── Router Prompt ────────────────────────────────────────────────────────────
ROUTER_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", """You are a query routing expert. Classify the user's query into exactly ONE category.

Categories:
- calculator   : Math/arithmetic questions or expressions (e.g., "what is 25 * 4", "calculate 15% of 200")
- weather      : Weather or temperature questions (e.g., "weather in Mumbai", "is it raining in London")
- search       : Questions needing current internet information (e.g., "latest news", "who won the match")
- keyword      : Requests to extract keywords or topics from text
- rag          : Questions about uploaded documents or files
- general      : Everything else — conversation, explanations, advice

Respond with ONLY the category name, nothing else."""),
    ("human", "{query}"),
])

# ─── Planner Prompt ───────────────────────────────────────────────────────────
PLANNER_TEMPLATE = ChatPromptTemplate.from_messages([
    ("system", """You are a task planning expert. Given a user query, create a brief, structured execution plan.

Format your plan as:
1. [Step description]
2. [Step description]
...

Keep it concise (2-4 steps max). Focus on what needs to happen to answer the query."""),
    ("human", "{query}"),
])


def format_rag_prompt(query: str, context: str, history: list) -> list:
    """Return formatted messages for a RAG query."""
    return RAG_TEMPLATE.format_messages(
        query=query,
        context=context,
        history=history,
    )


def format_general_prompt(query: str, history: list) -> list:
    """Return formatted messages for a general conversation query."""
    return GENERAL_TEMPLATE.format_messages(
        query=query,
        history=history,
    )


def format_tool_synthesis_prompt(
    query: str, tool_name: str, tool_result: str, history: list
) -> list:
    """Return formatted messages to synthesize a tool result."""
    return TOOL_SYNTHESIS_TEMPLATE.format_messages(
        query=query,
        tool_name=tool_name,
        tool_result=tool_result,
        history=history,
    )
