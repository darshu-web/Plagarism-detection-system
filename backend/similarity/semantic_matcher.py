"""
Semantic Context Matching for Advanced Plagiarism Detection.
Uses LLM (Gemini) to detect sophisticated paraphrasing and "tortured phrases".
"""

from typing import Dict, Optional
import logging
import os

logger = logging.getLogger(__name__)

# Try to import Gemini (optional dependency)
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed. Semantic context matching disabled.")


class SemanticMatcher:
    """
    LLM-based semantic context analysis for plagiarism detection.
    Detects:
    - Tortured phrases (thesaurus attacks)
    - Structural paraphrasing
    - Intent preservation despite word changes
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini API for semantic analysis.
        
        Args:
            api_key: Gemini API key (or uses GEMINI_API_KEY env var)
        """
        self.enabled = GEMINI_AVAILABLE
        
        if not self.enabled:
            logger.warning("Semantic matcher disabled (Gemini SDK not available)")
            return
        
        # Get API key from environment or parameter
        api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not api_key:
            logger.warning("GEMINI_API_KEY not set. Semantic context matching disabled.")
            self.enabled = False
            return
        
        # Configure Gemini
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("Semantic matcher initialized with Gemini API")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self.enabled = False
    
    def analyze_semantic_context(
        self,
        student_text: str,
        source_text: str,
        max_length: int = 2000
    ) -> Dict:
        """
        Analyze semantic plagiarism using LLM context matching.
        
        This is the "Turnitin-level" detection that catches:
        - Synonymized content ("counterfeit consciousness" = "artificial intelligence")
        - Structurally paraphrased paragraphs
        - Intent preservation despite heavy rewriting
        
        Args:
            student_text: Text from student submission
            source_text: Text from potential source
            max_length: Maximum text length to analyze (tokens limit)
            
        Returns:
            {
                'score': 0-100 (semantic similarity percentage),
                'is_paraphrased': bool,
                'explanation': str (detailed analysis),
                'tortured_phrases': List[str] (detected suspicious synonyms),
                'structural_similarity': 0-100
            }
        """
        if not self.enabled:
            return {
                'score': 0,
                'is_paraphrased': False,
                'explanation': 'Semantic analysis disabled (Gemini not configured)',
                'tortured_phrases': [],
                'structural_similarity': 0
            }
        
        # Truncate texts if too long
        student_text = student_text[:max_length]
        source_text = source_text[:max_length]
        
        # Construct the analysis prompt
        prompt = f"""You are an expert Academic Integrity Officer. Analyze the following two text segments for SEMANTIC PLAGIARISM.

**STUDENT TEXT:**
{student_text}

**SOURCE TEXT:**
{source_text}

**YOUR TASK:**
1. **Ignore direct word-for-word matches** - focus on meaning and structure.
2. **Identify "Tortured Phrases"** - suspicious synonym replacements (e.g., "counterfeit consciousness" instead of "artificial intelligence", "rain forest" instead of "rainforest").
3. **Detect Structural Paraphrasing** - sentence order changed but logic flow identical.
4. **Evaluate Intent Preservation** - does the student text convey the same ideas/arguments?

**OUTPUT FORMAT (JSON):**
{{
  "semantic_similarity_score": 0-100,
  "is_paraphrased_plagiarism": true/false,
  "explanation": "Brief 2-3 sentence analysis",
  "tortured_phrases": ["phrase1", "phrase2"],
  "structural_similarity": 0-100
}}

**SCORING GUIDE:**
- 0-25: Different content
- 26-50: Some overlap, not plagiarism
- 51-75: Significant similarity, possible paraphrasing
- 76-100: High likelihood of paraphrased plagiarism

Respond ONLY with valid JSON."""

        try:
            # Call Gemini API
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Try to parse JSON response
            import json
            # Remove markdown code blocks if present
            if '```json' in result_text:
                result_text = result_text.split('```json')[1].split('```')[0].strip()
            elif '```' in result_text:
                result_text = result_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(result_text)
            
            # Standardize keys
            return {
                'score': result.get('semantic_similarity_score', 0),
                'is_paraphrased': result.get('is_paraphrased_plagiarism', False),
                'explanation': result.get('explanation', ''),
                'tortured_phrases': result.get('tortured_phrases', []),
                'structural_similarity': result.get('structural_similarity', 0)
            }
            
        except Exception as e:
            logger.error(f"Semantic analysis failed: {e}")
            return {
                'score': 0,
                'is_paraphrased': False,
                'explanation': f'Analysis error: {str(e)}',
                'tortured_phrases': [],
                'structural_similarity': 0
            }
    
    def batch_analyze(
        self,
        student_segments: list[str],
        source_segments: list[str]
    ) -> list[Dict]:
        """
        Analyze multiple text segment pairs in batch.
        
        Args:
            student_segments: List of student text segments
            source_segments: List of corresponding source segments
            
        Returns:
            List of analysis results
        """
        if len(student_segments) != len(source_segments):
            logger.error("Segment count mismatch in batch_analyze")
            return []
        
        results = []
        for student, source in zip(student_segments, source_segments):
            result = self.analyze_semantic_context(student, source)
            results.append(result)
        
        return results


# Global instance
_semantic_matcher = None

def get_semantic_matcher() -> SemanticMatcher:
    """
    Get or create global SemanticMatcher instance (singleton).
    """
    global _semantic_matcher
    if _semantic_matcher is None:
        _semantic_matcher = SemanticMatcher()
    return _semantic_matcher
