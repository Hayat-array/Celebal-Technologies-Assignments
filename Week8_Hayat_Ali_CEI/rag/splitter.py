"""
rag/splitter.py – Text chunking for the RAG pipeline.
Splits documents into overlapping chunks for optimal retrieval.
"""

from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import config
from utils.logger import get_logger

logger = get_logger("rag.splitter")


def split_documents(
    documents: List[Document],
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> List[Document]:
    """
    Split a list of Documents into smaller overlapping chunks.

    Parameters
    ----------
    documents    : List of LangChain Document objects
    chunk_size   : Characters per chunk (default from config)
    chunk_overlap: Overlap between chunks (default from config)

    Returns
    -------
    List[Document] — chunked documents with metadata preserved
    """
    _chunk_size = chunk_size or config.rag.CHUNK_SIZE
    _chunk_overlap = chunk_overlap or config.rag.CHUNK_OVERLAP

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=_chunk_size,
        chunk_overlap=_chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    # Add chunk index to metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
        chunk.metadata["chunk_total"] = len(chunks)

    logger.info(
        "Split %d documents into %d chunks (size=%d, overlap=%d)",
        len(documents), len(chunks), _chunk_size, _chunk_overlap,
    )
    return chunks


def split_text(
    text: str,
    chunk_size: int = None,
    chunk_overlap: int = None,
    metadata: dict = None,
) -> List[Document]:
    """
    Split a raw text string into Document chunks.

    Useful when you have text content but no pre-existing Document object.
    """
    doc = Document(page_content=text, metadata=metadata or {})
    return split_documents([doc], chunk_size, chunk_overlap)
