"""Web retrieval module for plagiarism detection."""

from .web_search import (
    WebSearcher,
    ContentExtractor,
    generate_search_queries,
    search_and_extract
)

__all__ = [
    'WebSearcher',
    'ContentExtractor',
    'generate_search_queries',
    'search_and_extract'
]
