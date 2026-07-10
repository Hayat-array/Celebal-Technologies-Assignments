"""
tools/keyword.py – Keyword extraction tool using YAKE (Yet Another Keyword Extractor).
Extracts the most relevant keywords and phrases from any text.
"""

from langchain_core.tools import tool
from utils.logger import get_logger

logger = get_logger("tools.keyword")


@tool
def keyword_extractor(text: str) -> str:
    """
    Extract the most important keywords and key phrases from a given text.

    Use this tool when the user wants to identify the main topics,
    important terms, or key phrases from a piece of text.

    Parameters
    ----------
    text : str
        The text to extract keywords from. Can be any length.
    """
    logger.info("Keyword extractor invoked on text of length %d", len(text))

    if not text.strip():
        return "❌ Please provide some text to extract keywords from."

    if len(text) < 20:
        return "❌ Text too short for keyword extraction. Please provide more content."

    try:
        import yake
        # YAKE configuration
        language = "en"
        max_ngram_size = 3        # Up to 3-word phrases
        deduplication_threshold = 0.9
        num_keywords = 15

        kw_extractor = yake.KeywordExtractor(
            lan=language,
            n=max_ngram_size,
            dedupLim=deduplication_threshold,
            top=num_keywords,
            features=None,
        )

        keywords = kw_extractor.extract_keywords(text)

        if not keywords:
            return "No significant keywords found in the provided text."

        # Sort by score (lower = more relevant in YAKE)
        keywords.sort(key=lambda x: x[1])

        lines = ["**🔑 Extracted Keywords & Key Phrases:**\n"]
        for i, (kw, score) in enumerate(keywords, 1):
            # Normalize score to 0-100 relevance
            relevance = max(0, min(100, int((1 - score) * 100)))
            bar = "█" * (relevance // 10) + "░" * (10 - relevance // 10)
            lines.append(f"{i:>2}. **{kw}** — Relevance: {relevance}% `{bar}`")

        lines.append(f"\n*Extracted {len(keywords)} keywords from {len(text.split())} words*")
        result = "\n".join(lines)
        logger.info("Keyword extraction complete: %d keywords found", len(keywords))
        return result

    except ImportError:
        logger.error("YAKE not installed")
        return "❌ Keyword extraction requires the `yake` package. Run: pip install yake"
    except Exception as exc:
        logger.error("Keyword extraction failed: %s", exc)
        return f"❌ Keyword extraction failed: {exc}"


@tool
def summarize_keywords(texts: str) -> str:
    """
    Given multiple texts separated by '|||', extract and compare keywords from each.

    Parameters
    ----------
    texts : str
        Multiple texts separated by '|||'
    """
    parts = [t.strip() for t in texts.split("|||") if t.strip()]
    if len(parts) < 2:
        return keyword_extractor.invoke(texts)

    results = []
    for i, text in enumerate(parts, 1):
        results.append(f"### Text {i}:")
        results.append(keyword_extractor.invoke(text))
        results.append("")

    return "\n".join(results)
