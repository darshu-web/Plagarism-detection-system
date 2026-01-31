import spacy
from typing import List, Tuple
import re

# Load spaCy model (will be downloaded in Docker build)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("⚠️  spaCy model not found. Run: python -m spacy download en_core_web_sm")
    nlp = None


class TextSegmenter:
    """Segment text into sentences and paragraphs with character offsets"""
    
    @staticmethod
    def segment_into_paragraphs(text: str) -> List[dict]:
        """
        Split text into paragraphs with character offsets.
        Returns list of {index, text, char_start, char_end}
        """
        paragraphs = []
        
        # Split by double newlines (common paragraph delimiter)
        para_pattern = r'\n\s*\n'
        para_splits = re.split(para_pattern, text)
        
        char_pos = 0
        for idx, para_text in enumerate(para_splits):
            if para_text.strip():
                # Find actual position in original text
                char_start = text.find(para_text, char_pos)
                char_end = char_start + len(para_text)
                
                paragraphs.append({
                    "index": idx,
                    "text": para_text.strip(),
                    "char_start": char_start,
                    "char_end": char_end
                })
                
                char_pos = char_end
        
        return paragraphs
    
    @staticmethod
    def segment_into_sentences(text: str) -> List[dict]:
        """
        Split text into sentences using spaCy.
        Returns list of {index, text, char_start, char_end}
        """
        if not nlp:
            # Fallback: simple sentence splitting
            return TextSegmenter._simple_sentence_split(text)
        
        doc = nlp(text)
        sentences = []
        
        for idx, sent in enumerate(doc.sents):
            sentences.append({
                "index": idx,
                "text": sent.text.strip(),
                "char_start": sent.start_char,
                "char_end": sent.end_char
            })
        
        return sentences
    
    @staticmethod
    def _simple_sentence_split(text: str) -> List[dict]:
        """Fallback simple sentence splitter"""
        # Split on . ! ? followed by space and capital letter
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z])'
        sent_splits = re.split(sentence_pattern, text)
        
        sentences = []
        char_pos = 0
        
        for idx, sent_text in enumerate(sent_splits):
            if sent_text.strip():
                char_start = text.find(sent_text, char_pos)
                char_end = char_start + len(sent_text)
                
                sentences.append({
                    "index": idx,
                    "text": sent_text.strip(),
                    "char_start": char_start,
                    "char_end": char_end
                })
                
                char_pos = char_end
        
        return sentences
    
    @staticmethod
    def detect_sections(text: str) -> List[dict]:
        """
        Detect common paper sections (Introduction, Methods, Results, etc.)
        Returns list of {title, char_start, char_end}
        """
        sections = []
        
        # Common academic section headers
        section_patterns = [
            r'^(Abstract|ABSTRACT)[\s:]*$',
            r'^(Introduction|INTRODUCTION)[\s:]*$',
            r'^(Background|BACKGROUND)[\s:]*$',
            r'^(Method[s]?|METHOD[S]?)[\s:]*$',
            r'^(Result[s]?|RESULT[S]?)[\s:]*$',
            r'^(Discussion|DISCUSSION)[\s:]*$',
            r'^(Conclusion[s]?|CONCLUSION[S]?)[\s:]*$',
            r'^(Reference[s]?|REFERENCE[S]?|Bibliography|BIBLIOGRAPHY)[\s:]*$',
            r'^(Acknowledgment[s]?|ACKNOWLEDGMENT[S]?)[\s:]*$'
        ]
        
        lines = text.split('\n')
        char_pos = 0
        
        for line in lines:
            for pattern in section_patterns:
                if re.match(pattern, line.strip()):
                    sections.append({
                        "title": line.strip(),
                        "char_start": char_pos,
                        "char_end": char_pos + len(line)
                    })
                    break
            
            char_pos += len(line) + 1  # +1 for newline
        
        return sections
