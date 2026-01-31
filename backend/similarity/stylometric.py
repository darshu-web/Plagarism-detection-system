from typing import List, Dict, Tuple
import textstat
import spacy
import numpy as np
from collections import Counter

class StylometricAnalyzer:
    """
    Analyzes writing style consistency (Intrinsic Plagiarism Detection).
    """
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model not found, though should be installed
            import en_core_web_sm
            self.nlp = en_core_web_sm.load()
            
    def analyze_text(self, text: str) -> Dict[str, float]:
        """
        Analyze a single block of text for stylometric features.
        """
        if not text:
            return {}
            
        doc = self.nlp(text)
        
        # 1. Vocabulary Richness (Type-Token Ratio)
        words = [token.text.lower() for token in doc if not token.is_punct]
        unique_words = set(words)
        ttr = len(unique_words) / len(words) if words else 0.0
        
        # 2. Syntactic Complexity (POS Ratios)
        pos_counts = Counter(token.pos_ for token in doc)
        total_tokens = len(doc)
        noun_ratio = pos_counts.get("NOUN", 0) / total_tokens if total_tokens else 0
        verb_ratio = pos_counts.get("VERB", 0) / total_tokens if total_tokens else 0
        adj_ratio = pos_counts.get("ADJ", 0) / total_tokens if total_tokens else 0
        
        # 3. Readability Score
        try:
            readability_score = textstat.flesch_kincaid_grade(text)
        except:
            readability_score = 0.0
            
        return {
            "ttr": ttr,
            "noun_ratio": noun_ratio,
            "verb_ratio": verb_ratio,
            "adj_ratio": adj_ratio,
            "readability": readability_score,
            "avg_sentence_len": sum(len(sent) for sent in doc.sents) / len(list(doc.sents)) if list(doc.sents) else 0
        }

    def compute_consistency_score(self, paragraphs: List[str]) -> float:
        """
        Compute stylometric consistency score across paragraphs.
        Returns a score from 0.0 (highly inconsistent) to 1.0 (consistent).
        """
        if len(paragraphs) < 2:
            return 1.0
            
        metrics_list = []
        for p in paragraphs:
            if len(p.split()) > 30: # Only analyze substantial paragraphs
                metrics_list.append(self.analyze_text(p))
        
        if len(metrics_list) < 2:
            return 1.0
            
        # Calculate standard deviation for key metrics
        ttrs = [m['ttr'] for m in metrics_list]
        readabilities = [m['readability'] for m in metrics_list]
        
        ttr_std = np.std(ttrs)
        readability_std = np.std(readabilities)
        
        # Normalize deviations (heuristic thresholds)
        # High deviation = low consistency = possible plagiarism
        
        # Heuristic: consistent writing has TTR std < 0.1 and Grade Level std < 3.0
        ttr_penalty = min(1.0, ttr_std / 0.15)
        readability_penalty = min(1.0, readability_std / 4.0)
        
        inconsistency = (ttr_penalty + readability_penalty) / 2
        
        return 1.0 - inconsistency
