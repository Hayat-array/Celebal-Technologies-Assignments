"""
rag/loader.py – Document loading from PDF, TXT, and Markdown files.
"""

import os
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from utils.logger import get_logger

logger = get_logger("rag.loader")


def load_pdf(file_path: str) -> List[Document]:
    """Load a PDF file and return a list of LangChain Documents (one per page)."""
    try:
        from langchain_community.document_loaders import PyPDFLoader
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        logger.info("PDF loaded: %s — %d pages", Path(file_path).name, len(docs))
        return docs
    except ImportError:
        raise ImportError("PyPDF not installed. Run: pip install pypdf")
    except Exception as exc:
        logger.error("Failed to load PDF %s: %s", file_path, exc)
        raise


def load_text(file_path: str) -> List[Document]:
    """Load a plain text file and return a single Document."""
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    doc = Document(
        page_content=content,
        metadata={"source": file_path, "file_type": "text"},
    )
    logger.info("Text file loaded: %s (%d chars)", Path(file_path).name, len(content))
    return [doc]


def load_document(file_path: str) -> List[Document]:
    """
    Load any supported document type.
    Supports: .pdf, .txt, .md

    Parameters
    ----------
    file_path : str
        Absolute or relative path to the document.

    Returns
    -------
    List[Document] — LangChain Document objects with page_content and metadata
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    # Add source metadata to all docs
    metadata_base = {
        "source": str(path),
        "filename": path.name,
        "file_type": ext.lstrip("."),
    }

    if ext == ".pdf":
        docs = load_pdf(file_path)
    elif ext in (".txt", ".md", ".text"):
        docs = load_text(file_path)
    else:
        raise ValueError(
            f"Unsupported file type: '{ext}'. Supported: .pdf, .txt, .md"
        )

    # Merge base metadata
    for doc in docs:
        doc.metadata.update({k: v for k, v in metadata_base.items()
                              if k not in doc.metadata})
    return docs


def load_directory(directory: str, recursive: bool = False) -> List[Document]:
    """Load all supported documents from a directory."""
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    pattern = "**/*" if recursive else "*"
    all_docs: List[Document] = []
    supported_extensions = {".pdf", ".txt", ".md"}

    for file_path in dir_path.glob(pattern):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            try:
                docs = load_document(str(file_path))
                all_docs.extend(docs)
            except Exception as exc:
                logger.warning("Skipping %s: %s", file_path.name, exc)

    logger.info("Loaded %d documents from directory: %s", len(all_docs), directory)
    return all_docs
