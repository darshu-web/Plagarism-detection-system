import logging
from typing import List, Dict, Set
from config import settings

logger = logging.getLogger(__name__)

class TurnitinStyleScorer:
    """
    Implements a Word-Count based Similarity Index.
    Matches are treated as binary (Matched vs Not Matched) 
    at the document level to prevent percentage skewing.
    """

    def __init__(self):
        # Turnitin-style color thresholds
        self.thresholds = {
            "BLUE": (0, 0),        # No matching text
            "GREEN": (1, 24),     # 1 word to 24%
            "YELLOW": (25, 49),   # 25% to 49%
            "ORANGE": (50, 74),   # 50% to 74%
            "RED": (75, 100)      # 75% to 100%
        }

    def compute_similarity_index(self, matches: List[Dict], total_word_count: int) -> Dict:
        """
        Calculates the overall similarity index by identifying unique matched words.
        
        Args:
            matches: List of dicts with 'start_word_index' and 'end_word_index'
            total_word_count: Total words in the submitted document
        """
        if total_word_count <= 0:
            return {
                "similarity_index": 0,
                "matched_words": 0,
                "total_words": 0,
                "report_color": "BLUE",
                "status": "PROCESSED"
            }

        # Use a set to track unique word indices that are flagged as "similar"
        # This prevents double-counting overlapping sources
        matched_indices: Set[int] = set()

        for match in matches:
            # Add every word index in the range [start, end)
            start = match.get('start_word_index', 0)
            end = match.get('end_word_index', 0)
            
            # Sanity check
            start = max(0, start)
            end = min(total_word_count, end)
            
            for i in range(start, end):
                matched_indices.add(i)

        # The Turnitin Formula: (Matched / Total)
        match_count = len(matched_indices)
        similarity_index = (match_count / total_word_count) * 100
        
        # Round to nearest whole number like Turnitin
        final_score = round(similarity_index)

        return {
            "similarity_index": final_score,
            "matched_words": match_count,
            "total_words": total_word_count,
            "report_color": self._get_color_code(final_score),
            "status": "PROCESSED"
        }

    def _get_color_code(self, score: int) -> str:
        if score == 0: return "BLUE"
        if score <= 24: return "GREEN"
        if score <= 49: return "YELLOW"
        if score <= 74: return "ORANGE"
        return "RED"

# Global instance
scorer = TurnitinStyleScorer()
