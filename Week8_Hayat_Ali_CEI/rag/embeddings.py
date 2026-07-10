"""
rag/embeddings.py – Embedding model factory for the RAG pipeline.
Uses HuggingFace sentence-transformers (fully local, no API key needed).
"""

from functools import lru_cache
from config import config
from utils.logger import get_logger

logger = get_logger("rag.embeddings")


@lru_cache(maxsize=1)
def get_embeddings():
    """
    Return a cached HuggingFace embedding model.

    Default model: BAAI/bge-small-en-v1.5
    - 384-dimensional embeddings
    - Excellent retrieval quality
    - Fast inference, ~130MB download on first use
    """
    model_name = config.rag.EMBEDDING_MODEL
    logger.info("Loading embedding model: %s", model_name)

    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        embeddings = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        logger.info("Embedding model loaded successfully: %s", model_name)
        return embeddings

    except ImportError:
        raise ImportError(
            "HuggingFace embeddings not installed. "
            "Run: pip install langchain-huggingface sentence-transformers"
        )
    except Exception as exc:
        logger.error("Failed to load embedding model %s: %s", model_name, exc)
        raise


def embed_query(query: str) -> list:
    """Return the embedding vector for a single query string."""
    embeddings = get_embeddings()
    return embeddings.embed_query(query)


def embed_documents(texts: list) -> list:
    """Return embedding vectors for a list of text strings."""
    embeddings = get_embeddings()
    return embeddings.embed_documents(texts)
