"""
Test SearXNG integration.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from retrieval.web_search import WebSearcher


def test_searxng_initialization():
    """Test WebSearcher initializes with SearXNG URL."""
    searcher = WebSearcher(searxng_url="http://localhost:8080")
    
    assert searcher.searxng_url == "http://localhost:8080"
    assert hasattr(searcher, 'search_searxng')


def test_no_duckduckgo_dependency():
    """Verify DuckDuckGo is not imported."""
    searcher = WebSearcher()
    
    # Should not have DDGS attribute (old DuckDuckGo client)
    assert not hasattr(searcher, 'ddgs')


def test_wikipedia_fallback():
    """Test Wikipedia search works as fallback."""
    searcher = WebSearcher()
    
    results = searcher.search_wikipedia("Python programming", max_results=2)
    
    assert isinstance(results, list)
    if len(results) > 0:
        assert 'wikipedia' in results[0]['source_type']
        assert 'url' in results[0]
        assert 'title' in results[0]


def test_search_multiple_queries():
    """Test hybrid search with multiple queries."""
    searcher = WebSearcher()
    
    queries = ["machine learning", "artificial intelligence"]
    
    results = searcher.search_multiple_queries(queries, max_results_per_query=2)
    
    assert isinstance(results, list)
    # Should have results from Wikipedia at minimum
    # (SearXNG may not be running in test environment)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
