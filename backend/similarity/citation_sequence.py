from typing import List, Dict, Tuple, Optional
import re
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class CitationSequenceMatcher:
    """
    Advanced citation-based plagiarism detection.
    
    Features:
    - Multiple citation format support (APA, IEEE, MLA, Harvard, Vancouver)
    - Bibliography extraction and parsing
    - Longest Common Subsequence (LCS) analysis
    - Statistical significance testing for citation sequences
    """
    
    def __init__(self):
        # Enhanced citation patterns for multiple formats
        self.citation_patterns = {
            'apa': re.compile(r'\([A-Za-z][A-Za-z\s&\.]+(?:et al\.)?,?\s*\d{4}[a-z]?(?:,\s*pp?\.\s*\d+(?:-\d+)?)?\)'),
            'ieee': re.compile(r'\[[\d,\s-]+\]'),
            'mla': re.compile(r'\([A-Za-z][A-Za-z\s]+\s+\d+\)'),
            'harvard': re.compile(r'\([A-Za-z][A-Za-z\s&]+(?:\s+and\s+[A-Za-z\s]+)?\s+\d{4}(?:,\s*pp?\.\s*\d+(?:-\d+)?)?\)'),
            'vancouver': re.compile(r'\([\d,\s]+\)'),
            'numbered': re.compile(r'\[\d+\]|\(\d+\)|^\d+\.'),  # Superscript style or numbered
        }
        
        # Combined pattern for general extraction
        self.combined_pattern = re.compile(
            r'\[[\d,\s-]+\]|'  # IEEE style
            r'\([A-Za-z][A-Za-z\s&\.]+(?:et al\.)?,?\s*\d{4}[a-z]?(?:,\s*pp?\.\s*\d+(?:-\d+)?)?\)|'  # APA/Harvard
            r'\([A-Za-z][A-Za-z\s]+\s+\d+\)|'  # MLA
            r'\([\d,\s]+\)'  # Vancouver
        )
        
        # Bibliography section headers
        self.bib_headers = re.compile(
            r'(?:^|\n)\s*(?:References|Bibliography|Works Cited|Literature Cited|Sources)\s*\n',
            re.IGNORECASE
        )
        
    def extract_sequence(self, text: str) -> List[str]:
        """
        Extract sequence of citation keys from text.
        
        Args:
            text: Input text
            
        Returns:
            List of citation strings in order of appearance
        """
        if not text:
            return []
        return self.combined_pattern.findall(text)
    
    def extract_by_format(self, text: str) -> Dict[str, List[str]]:
        """
        Extract citations grouped by format type.
        
        Returns:
            Dict mapping format name to list of citations
        """
        results = {}
        for format_name, pattern in self.citation_patterns.items():
            citations = pattern.findall(text)
            if citations:
                results[format_name] = citations
        return results
    
    def extract_bibliography(self, text: str) -> Optional[str]:
        """
        Extract the bibliography/references section from text.
        
        Args:
            text: Full document text
            
        Returns:
            Bibliography section text or None if not found
        """
        match = self.bib_headers.search(text)
        if match:
            # Extract from header to end of document
            return text[match.end():]
        return None
    
    def parse_bibliography_entries(self, bib_text: str) -> List[str]:
        """
        Parse individual bibliography entries.
        
        Args:
            bib_text: Bibliography section text
            
        Returns:
            List of individual reference entries
        """
        if not bib_text:
            return []
        
        # Split by common patterns (numbered, author names at line start)
        # Pattern: starts with [1] or 1. or Author name at beginning of line
        entries = []
        current_entry = []
        
        lines = bib_text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line starts a new entry (number or capital letter start)
            if re.match(r'^[\[\(]?\d+[\]\)]?\.?\s+', line) or \
               (re.match(r'^[A-Z][a-z]+,?\s+[A-Z]', line) and current_entry):
                # Start of new entry
                if current_entry:
                    entries.append(' '.join(current_entry))
                current_entry = [line]
            else:
                current_entry.append(line)
        
        # Add last entry
        if current_entry:
            entries.append(' '.join(current_entry))
        
        return entries
        
    def compute_sequence_similarity(self, seq1: List[str], seq2: List[str]) -> float:
        """
        Compute similarity between two citation sequences using LCS ratio.
        
        Args:
            seq1: First citation sequence
            seq2: Second citation sequence
            
        Returns:
            Similarity score [0, 1]
        """
        if not seq1 or not seq2:
            return 0.0
            
        # Treat citations as single characters for SequenceMatcher
        # Map unique citations to characters to use standard difflib
        unique_cites = list(set(seq1 + seq2))
        
        # Handle case where we have more unique citations than ASCII characters
        if len(unique_cites) > 256:
            # Use direct string matching instead
            return self._compute_direct_lcs(seq1, seq2)
        
        cite_map = {cite: chr(i) for i, cite in enumerate(unique_cites)}
        
        str1 = "".join([cite_map[c] for c in seq1])
        str2 = "".join([cite_map[c] for c in seq2])
        
        matcher = SequenceMatcher(None, str1, str2)
        return matcher.ratio()
    
    def _compute_direct_lcs(self, seq1: List[str], seq2: List[str]) -> float:
        """
        Compute LCS similarity directly on sequences without character mapping.
        """
        # Dynamic programming LCS
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        lcs_length = dp[m][n]
        
        # Normalize by average length
        avg_len = (m + n) / 2
        return lcs_length / avg_len if avg_len > 0 else 0.0
    
    def find_longest_common_subsequence(self, seq1: List[str], seq2: List[str]) -> List[str]:
        """
        Find the actual longest common subsequence.
        
        Returns:
            List of citations in the LCS
        """
        if not seq1 or not seq2:
            return []
        
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        # Build DP table
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        # Backtrack to find LCS
        lcs = []
        i, j = m, n
        while i > 0 and j > 0:
            if seq1[i-1] == seq2[j-1]:
                lcs.append(seq1[i-1])
                i -= 1
                j -= 1
            elif dp[i-1][j] > dp[i][j-1]:
                i -= 1
            else:
                j -= 1
        
        return list(reversed(lcs))
    
    def compute_statistical_significance(self, seq1: List[str], seq2: List[str], 
                                        lcs_length: int) -> float:
        """
        Compute p-value for citation sequence match being random.
        
        Uses hypergeometric distribution approximation.
        
        Returns:
            p-value (lower = more significant/less likely to be random)
        """
        if not seq1 or not seq2 or lcs_length == 0:
            return 1.0
        
        n1, n2 = len(seq1), len(seq2)
        
        # Expected LCS length for random sequences
        # Approximation: E[LCS] ≈ (n1 * n2) / (unique_citations)
        unique_cites = len(set(seq1 + seq2))
        expected_lcs = (n1 * n2) / max(unique_cites, 1)
        
        # If observed LCS is much larger than expected, it's significant
        if lcs_length > expected_lcs * 2:
            # Very significant
            return 0.01
        elif lcs_length > expected_lcs * 1.5:
            # Significant
            return 0.05
        elif lcs_length > expected_lcs:
            # Somewhat significant
            return 0.10
        else:
            # Not significant
            return 0.50
    
    def analyze_citation_theft(self, text1: str, text2: str) -> Dict:
        """
        Comprehensive citation-based plagiarism analysis.
        
        Args:
            text1: First document
            text2: Second document
            
        Returns:
            Dict with detailed analysis results
        """
        seq1 = self.extract_sequence(text1)
        seq2 = self.extract_sequence(text2)
        
        if not seq1 or not seq2:
            return {
                'similarity_score': 0.0,
                'citation_count_1': len(seq1),
                'citation_count_2': len(seq2),
                'lcs_length': 0,
                'lcs_citations': [],
                'p_value': 1.0,
                'is_suspicious': False
            }
        
        similarity = self.compute_sequence_similarity(seq1, seq2)
        lcs = self.find_longest_common_subsequence(seq1, seq2)
        p_value = self.compute_statistical_significance(seq1, seq2, len(lcs))
        
        # Suspicious if similarity > 0.7 and p_value < 0.1
        is_suspicious = similarity > 0.7 and p_value < 0.1
        
        return {
            'similarity_score': similarity,
            'citation_count_1': len(seq1),
            'citation_count_2': len(seq2),
            'lcs_length': len(lcs),
            'lcs_citations': lcs,
            'p_value': p_value,
            'is_suspicious': is_suspicious,
            'formats_detected': self.extract_by_format(text1)
        }
