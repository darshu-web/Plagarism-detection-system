"""
Test ChromaDB Vector Store functionality.
"""

import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from retrieval.vector_store import VectorStore


def test_vector_store_initialization():
    """Test ChromaDB initialization."""
    store = VectorStore(persist_directory="./test_plagiarism_db")
    stats = store.get_collection_stats()
    
    assert stats is not None
    assert 'total_sources' in stats
    assert stats['collection_name'] == 'web_sources'


def test_add_sources():
    """Test adding sources to vector store."""
    store = VectorStore(persist_directory="./test_plagiarism_db")
    
    texts = [
        "Artificial intelligence is transforming modern healthcare.",
        "Machine learning algorithms can detect patterns in medical data.",
        "Python is a popular programming language for data science."
    ]
    urls = [
        "https://example.com/ai-healthcare",
        "https://example.com/ml-medicine",
        "https://example.com/python-ds"
    ]
    
    store.add_sources(texts, urls)
    
    stats = store.get_collection_stats()
    assert stats['total_sources'] >= 3


def test_semantic_search():
    """Test semantic similarity search."""
    store = VectorStore(persist_directory="./test_plagiarism_db")
    
    # Add test sources
    texts = [
        "Artificial intelligence is revolutionizing healthcare industry.",
        "Dogs are popular pets for families.",
        "The solar system has eight planets."
    ]
    urls = [
        "https://example.com/ai",
        "https://example.com/dogs",
        "https://example.com/solar"
    ]
    
    store.add_sources(texts, urls)
    
    # Search for semantically similar text
    query = "AI is changing medical field"
    results = store.search_semantic(query, n_results=3)
    
    assert len(results) > 0
    # First result should be about AI/healthcare due to semantic similarity
    assert results[0]['similarity'] > 0.5


def test_tortured_phrases_detection():
    """Test detection of 'tortured phrases' (synonym attacks)."""
    store = VectorStore(persist_directory="./test_plagiarism_db")
    
    # Original phrase
    original = "Artificial intelligence systems can process natural language."
    
    # Tortured phrase (synonymized)
    tortured = "Counterfeit consciousness frameworks can interpret organic dialect."
    
    store.add_sources([original], ["https://example.com/original"])
    
    # Should still find high semantic similarity
    results = store.search_semantic(tortured, n_results=1)
    
    assert len(results) > 0
    # High semantic similarity despite different words
    assert results[0]['similarity'] > 0.6


def test_multilingual_model():
    """Test multilingual SBERT model is loaded correctly."""
    store = VectorStore(persist_directory="./test_plagiarism_db")
    
    # Verify model is multilingual
    assert store.model is not None
    assert 'multilingual' in store.model.model_card_data.model_id.lower() or \
           'paraphrase' in store.model.model_card_data.model_id.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
