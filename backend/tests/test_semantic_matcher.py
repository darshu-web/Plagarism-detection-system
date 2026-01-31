"""
Test Semantic Matcher with LLM analysis.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from similarity.semantic_matcher import SemanticMatcher, get_semantic_matcher


def test_semantic_matcher_initialization():
    """Test SemanticMatcher initializes correctly."""
    matcher = SemanticMatcher()
    
    # Should initialize even without API key (will be disabled)
    assert matcher is not None


def test_tortured_phrase_detection():
    """Test detection of tortured phrases (thesaurus attacks)."""
    matcher = get_semantic_matcher()
    
    if not matcher.enabled:
        pytest.skip("Gemini API not configured")
    
    student_text = "Counterfeit consciousness is revolutionizing contemporary medical services."
    source_text = "Artificial intelligence is transforming modern healthcare."
    
    result = matcher.analyze_semantic_context(student_text, source_text)
    
    assert 'score' in result
    assert 'is_paraphrased' in result
    assert 'tortured_phrases' in result
    
    # Should detect high semantic similarity despite different words
    assert result['score'] > 50


def test_structural_paraphrasing():
    """Test detection of structural paraphrasing."""
    matcher = get_semantic_matcher()
    
    if not matcher.enabled:
        pytest.skip("Gemini API not configured")
    
    student_text = "The research methodology involved data collection, analysis, and interpretation. Statistical methods were applied to ensure validity."
    source_text = "To ensure validity, statistical methods were employed. The methodology used included collecting data, analyzing it, and interpreting results."
    
    result = matcher.analyze_semantic_context(student_text, source_text)
    
    assert 'structural_similarity' in result
    # Should detect similar structure despite reordering
    assert result['structural_similarity'] > 50


def test_original_content():
    """Test that original content is not flagged."""
    matcher = get_semantic_matcher()
    
    if not matcher.enabled:
        pytest.skip("Gemini API not configured")
    
    student_text = "The quick brown fox jumped over the lazy dog."
    source_text = "Python is a programming language used for data science and machine learning."
    
    result = matcher.analyze_semantic_context(student_text, source_text)
    
    # Should have low similarity for unrelated content
    assert result['score'] < 30
    assert result['is_paraphrased'] == False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
