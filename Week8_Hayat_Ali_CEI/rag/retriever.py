"""
rag/retriever.py – High-level retriever that orchestrates the full RAG pipeline.
Handles document ingestion and context retrieval for the agent.
"""

from __future__ import annotations
from typing import List, Tuple
from pathlib import Path

from langchain_core.documents import Document
from config import config
from utils.logger import get_logger

logger = get_logger("rag.retriever")


def ingest_document(file_path: str) -> Tuple[int, str]:
    """
    Full document ingestion pipeline:
      1. Load document
      2. Split into chunks
      3. Embed and store in vector DB

    Parameters
    ----------
    file_path : str — path to the document file

    Returns
    -------
    (chunk_count, filename) tuple
    """
    from rag.loader import load_document
    from rag.splitter import split_documents
    from rag.vectorstore import add_documents

    filename = Path(file_path).name
    logger.info("Starting ingestion for: %s", filename)

    # Step 1: Load
    documents = load_document(file_path)
    logger.info("Loaded %d pages/sections from %s", len(documents), filename)

    # Step 2: Split
    chunks = split_documents(documents)
    logger.info("Split into %d chunks", len(chunks))

    # Step 3: Store
    add_documents(chunks)
    logger.info("Ingestion complete for %s: %d chunks indexed", filename, len(chunks))

    return len(chunks), filename


def retrieve_context(query: str, k: int = None) -> str:
    """
    Retrieve relevant context for a query from the vector store.

    Parameters
    ----------
    query : str — the user's question
    k     : int — number of chunks to retrieve

    Returns
    -------
    str — formatted context string to inject into the LLM prompt
    """
    from rag.vectorstore import similarity_search, has_documents

    if not has_documents():
        return ""

    _k = k or config.rag.TOP_K_RESULTS
    docs = similarity_search(query, k=_k)

    if not docs:
        return ""

    context_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("filename", doc.metadata.get("source", "Unknown"))
        page = doc.metadata.get("page", "")
        page_str = f", page {page + 1}" if page != "" else ""
        context_parts.append(
            f"[Source {i}: {source}{page_str}]\n{doc.page_content}"
        )

    context = "\n\n---\n\n".join(context_parts)
    logger.info("Retrieved %d context chunks for query: '%s…'", len(docs), query[:40])
    return context


def retrieve_documents(query: str, k: int = None) -> List[Document]:
    """Return raw Document objects (useful for evaluation or display)."""
    from rag.vectorstore import similarity_search
    return similarity_search(query, k=k or config.rag.TOP_K_RESULTS)


def has_knowledge() -> bool:
    """Return True if documents have been ingested into the vector store."""
    from rag.vectorstore import has_documents
    return has_documents()
