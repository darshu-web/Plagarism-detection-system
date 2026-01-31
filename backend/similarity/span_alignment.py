from difflib import SequenceMatcher
from typing import List, Tuple, Optional


class SpanAligner:
    """Align text spans between query and candidate documents"""
    
    @staticmethod
    def find_longest_common_substring(text1: str, text2: str, min_length: int = 20) -> Optional[Tuple[int, int, int, int, str]]:
        """
        Find longest common substring between two texts.
        Returns: (start1, end1, start2, end2, matched_text) or None
        """
        matcher = SequenceMatcher(None, text1, text2)
        match = matcher.find_longest_match(0, len(text1), 0, len(text2))
        
        if match.size >= min_length:
            matched_text = text1[match.a:match.a + match.size]
            return (match.a, match.a + match.size, match.b, match.b + match.size, matched_text)
        
        return None
    
    @staticmethod
    def find_all_matching_spans(
        query_text: str,
        candidate_text: str,
        min_length: int = 15,
        similarity_threshold: float = 0.8
    ) -> List[dict]:
        """
        Find all matching spans between query and candidate.
        Returns list of {query_start, query_end, candidate_start, candidate_end, matched_text, similarity}
        """
        spans = []
        matcher = SequenceMatcher(None, query_text, candidate_text)
        
        for match in matcher.get_matching_blocks():
            if match.size >= min_length:
                # Get the matched text
                matched_text = query_text[match.a:match.a + match.size]
                
                # Calculate similarity for this specific match
                # Use ratio of matched chars to a reasonable window size (not entire document)
                # This gives us the quality of the match itself
                # Since SequenceMatcher already found this as a match, we know it's exact
                # So the similarity is essentially 1.0 for exact matches
                # For fuzzy matching, use the ratio of the match
                local_sim = 1.0  # Exact match found by SequenceMatcher
                
                # Apply threshold to match size, not similarity
                # (since we're looking for significant chunks of text)
                spans.append({
                    'query_start': match.a,
                    'query_end': match.a + match.size,
                    'candidate_start': match.b,
                    'candidate_end': match.b + match.size,
                    'matched_text': matched_text.strip(),
                    'similarity': local_sim,
                    'match_length': match.size
                })
        
        return spans
    
    @staticmethod
    def fuzzy_match(text1: str, text2: str) -> float:
        """
        Compute fuzzy matching score using Levenshtein-based similarity.
        Returns similarity ratio in [0, 1]
        """
        try:
            from Levenshtein import ratio
            return ratio(text1, text2)
        except ImportError:
            # Fallback to difflib if python-Levenshtein not installed
            return SequenceMatcher(None, text1, text2).ratio()
    
    @staticmethod
    def align_sentences(
        query_sentences: List[str],
        candidate_sentences: List[str],
        threshold: float = 0.7
    ) -> List[dict]:
        """
        Align sentences between query and candidate documents.
        Returns list of aligned sentence pairs with similarity scores.
        """
        alignments = []
        
        for q_idx, q_sent in enumerate(query_sentences):
            best_match = None
            best_score = 0.0
            
            for c_idx, c_sent in enumerate(candidate_sentences):
                score = SpanAligner.fuzzy_match(q_sent.lower(), c_sent.lower())
                
                if score > best_score and score >= threshold:
                    best_score = score
                    best_match = c_idx
            
            if best_match is not None:
                alignments.append({
                    'query_idx': q_idx,
                    'candidate_idx': best_match,
                    'query_text': q_sent,
                    'candidate_text': candidate_sentences[best_match],
                    'similarity': best_score
                })
        
        return alignments
    
    @staticmethod
    def merge_overlapping_spans(spans: List[dict], key_start='query_start', key_end='query_end') -> List[dict]:
        """
        Merge overlapping spans to avoid double-counting.
        Spans should have keys specified by key_start and key_end.
        """
        if not spans:
            return []
        
        # Sort by start position
        sorted_spans = sorted(spans, key=lambda x: x[key_start])
        
        merged = [sorted_spans[0]]
        
        for current in sorted_spans[1:]:
            last = merged[-1]
            
            # Check for overlap
            if current[key_start] <= last[key_end]:
                # Merge: extend the last span
                merged[-1] = {
                    **last,
                    key_end: max(last[key_end], current[key_end]),
                    'similarity': max(last.get('similarity', 0), current.get('similarity', 0))
                }
            else:
                # No overlap: add as new span
                merged.append(current)
        
        return merged
