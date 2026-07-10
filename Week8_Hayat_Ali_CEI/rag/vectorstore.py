"""
rag/vectorstore.py – FAISS vector store management for the RAG pipeline.
Handles creation, persistence, and loading of the vector index.
"""

from __future__ import annotations
import os
from pathlib import Path
from typing import List, Optional

from langchain_core.documents import Document
from config import config
from utils.logger import get_logger

logger = get_logger("rag.vectorstore")

# Singleton store instance
_vectorstore = None
_index_path = Path(config.rag.FAISS_INDEX_PATH)


def _get_faiss():
    """Lazy import FAISS to avoid error if not installed."""
    try:
        from langchain_community.vectorstores import FAISS
        return FAISS
    except ImportError:
        raise ImportError("faiss-cpu not installed. Run: pip install faiss-cpu")


def get_vectorstore():
    """Return the current vector store instance, or None if empty."""
    return _vectorstore


def create_vectorstore(documents: List[Document]):
    """
    Create a new FAISS vector store from a list of Document chunks.
    Overwrites any existing index.

    Parameters
    ----------
    documents : List[Document]
        Chunked documents with embeddings to index.
    """
    global _vectorstore
    FAISS = _get_faiss()
    from rag.embeddings import get_embeddings

    logger.info("Creating FAISS index from %d document chunks…", len(documents))
    embeddings = get_embeddings()
    _vectorstore = FAISS.from_documents(documents, embeddings)
    _save_vectorstore()
    logger.info("FAISS index created and saved to: %s", _index_path)
    return _vectorstore


def add_documents(documents: List[Document]):
    """
    Add new document chunks to an existing vector store.
    Creates a new one if none exists.
    """
    global _vectorstore
    FAISS = _get_faiss()
    from rag.embeddings import get_embeddings

    if _vectorstore is None:
        _load_vectorstore()

    if _vectorstore is None:
        return create_vectorstore(documents)

    logger.info("Adding %d chunks to existing FAISS index…", len(documents))
    embeddings = get_embeddings()
    _vectorstore.add_documents(documents)
    _save_vectorstore()
    logger.info("FAISS index updated: %d new chunks added", len(documents))
    return _vectorstore


def _save_vectorstore():
    """Persist the FAISS index to disk."""
    global _vectorstore
    if _vectorstore is None:
        return
    _index_path.mkdir(parents=True, exist_ok=True)
    _vectorstore.save_local(str(_index_path))
    logger.debug("FAISS index saved to %s", _index_path)


def _load_vectorstore() -> Optional[object]:
    """Load the FAISS index from disk if it exists."""
    global _vectorstore
    FAISS = _get_faiss()
    from rag.embeddings import get_embeddings

    index_file = _index_path / "index.faiss"
    if not index_file.exists():
        logger.info("No existing FAISS index found at %s", _index_path)
        return None

    try:
        embeddings = get_embeddings()
        _vectorstore = FAISS.load_local(
            str(_index_path),
            embeddings,
            allow_dangerous_deserialization=True,
        )
        logger.info("FAISS index loaded from disk: %s", _index_path)
        return _vectorstore
    except Exception as exc:
        logger.error("Failed to load FAISS index: %s", exc)
        return None


def similarity_search(query: str, k: int = None) -> List[Document]:
    """
    Perform similarity search against the vector store.

    Parameters
    ----------
    query : str — the query text
    k     : int — number of top results to return (default from config)

    Returns
    -------
    List[Document] — the top-k most similar document chunks
    """
    global _vectorstore
    _k = k or config.rag.TOP_K_RESULTS

    if _vectorstore is None:
        _load_vectorstore()

    if _vectorstore is None:
        logger.warning("No vector store available — no documents uploaded yet")
        return []

    try:
        results = _vectorstore.similarity_search(query, k=_k)
        logger.info("Similarity search: query='%s…', found %d results", query[:40], len(results))
        return results
    except Exception as exc:
        logger.error("Similarity search failed: %s", exc)
        return []


def has_documents() -> bool:
    """Return True if the vector store has been initialized with documents."""
    global _vectorstore
    if _vectorstore is None:
        _load_vectorstore()
    return _vectorstore is not None


def reset_vectorstore():
    """Clear the vector store from memory and disk."""
    global _vectorstore
    _vectorstore = None
    import shutil
    if _index_path.exists():
        shutil.rmtree(_index_path)
        _index_path.mkdir(parents=True, exist_ok=True)
    logger.info("Vector store reset complete")


# Auto-load on import
_load_vectorstore()
