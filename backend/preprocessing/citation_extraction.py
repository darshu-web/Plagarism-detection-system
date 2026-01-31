import re
from typing import List, Set


class CitationExtractor:
    """Extract citations and bibliography from academic documents"""
    
    # DOI pattern
    DOI_PATTERN = r'\b(10\.\d{4,}/[^\s]+)\b'
    
    # URL pattern
    URL_PATTERN = r'https?://[^\s<>"{}|\\^`\[\]]+'
    
    # Common citation patterns (simplified)
    CITATION_PATTERNS = [
        # APA: (Author, Year)
        r'\(([A-Z][a-z]+(?:\s+(?:and|&)\s+[A-Z][a-z]+)?),?\s+\d{4}\)',
        # IEEE: [1], [2-5]
        r'\[\s*\d+(?:\s*[-,]\s*\d+)*\s*\]',
        # In-text: Author (Year)
        r'([A-Z][a-z]+(?:\s+et\s+al\.?)?)\s+\(\d{4}\)'
    ]
    
    @staticmethod
    def extract_bibliography(text: str) -> dict:
        """
        Extract bibliography section and parse references.
        Returns {section_start, section_end, references: []}
        """
        # Find bibliography section
        bib_patterns = [
            r'\n\s*(References?|REFERENCES?|Bibliography|BIBLIOGRAPHY)\s*\n',
            r'\n\s*(\d+\.?\s+References?)\s*\n'
        ]
        
        bib_start = -1
        for pattern in bib_patterns:
            match = re.search(pattern, text)
            if match:
                bib_start = match.start()
                break
        
        if bib_start == -1:
            return {"section_start": None, "section_end": None, "references": []}
        
        # Bibliography is from this point to end (or next major section)
        bib_text = text[bib_start:]
        
        # Extract individual references (simple heuristic: numbered or line-separated)
        references = CitationExtractor._parse_references(bib_text)
        
        return {
            "section_start": bib_start,
            "section_end": len(text),
            "references": references
        }
    
    @staticmethod
    def _parse_references(bib_text: str) -> List[dict]:
        """Parse individual references from bibliography"""
        references = []
        
        # Split by numbering [1], [2] or 1., 2.
        ref_pattern = r'(?:\[\d+\]|\d+\.)\s*'
        ref_splits = re.split(ref_pattern, bib_text)
        
        for ref_text in ref_splits[1:]:  # Skip first empty split
            if len(ref_text.strip()) > 20:  # Valid reference
                # Extract DOIs and URLs
                dois = re.findall(CitationExtractor.DOI_PATTERN, ref_text)
                urls = re.findall(CitationExtractor.URL_PATTERN, ref_text)
                
                references.append({
                    "text": ref_text.strip()[:500],  # First 500 chars
                    "dois": dois,
                    "urls": urls
                })
        
        return references
    
    @staticmethod
    def extract_inline_citations(text: str) -> List[dict]:
        """
        Extract inline citations from text.
        Returns list of {text, char_start, char_end, type}
        """
        citations = []
        
        for pattern in CitationExtractor.CITATION_PATTERNS:
            for match in re.finditer(pattern, text):
                citations.append({
                    "text": match.group(0),
                    "char_start": match.start(),
                    "char_end": match.end(),
                    "type": "inline"
                })
        
        return citations
    
    @staticmethod
    def extract_dois(text: str) -> Set[str]:
        """Extract all DOIs from text"""
        return set(re.findall(CitationExtractor.DOI_PATTERN, text))
    
    @staticmethod
    def extract_urls(text: str) -> Set[str]:
        """Extract all URLs from text"""
        return set(re.findall(CitationExtractor.URL_PATTERN, text))
    
    @staticmethod
    def is_cited(source_url: str, bibliography: dict, inline_citations: List[dict]) -> bool:
        """
        Check if a source URL/DOI appears in citations.
        Used to determine citation_match_flag.
        """
        # Normalize URL
        source_normalized = source_url.lower().strip('/')
        
        # Check bibliography
        for ref in bibliography.get("references", []):
            for url in ref.get("urls", []):
                if url.lower().strip('/') == source_normalized:
                    return True
            for doi in ref.get("dois", []):
                if doi.lower() in source_normalized:
                    return True
        
        # Check inline citations (less reliable for URL matching)
        for citation in inline_citations:
            if source_normalized in citation["text"].lower():
                return True
        
        return False
