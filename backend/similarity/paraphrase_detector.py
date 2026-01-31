"""
Paraphrase detection using transformer models.
Detects semantically similar but lexically different text.
"""

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import torch.nn.functional as F
from typing import List, Tuple
import numpy as np


class ParaphraseDetector:
    """
    Paraphrase detection using fine-tuned transformer models.
    
    Available models:
    - 'microsoft/deberta-v3-base': High quality, general purpose
    - 'cross-encoder/quora-distilroberta-base': Optimized for paraphrase detection
    - 'sentence-transformers/paraphrase-MiniLM-L6-v2': Fast, good quality
    """
    
    def __init__(self, model_name: str = 'cross-encoder/quora-distilroberta-base'):
        """Initialize paraphrase detection model"""
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.to(self.device)
        self.model.eval()
    
    def detect_paraphrase(
        self,
        text1: str,
        text2: str,
        return_probability: bool = True
    ) -> float:
        """
        Detect if two texts are paraphrases.
        
        Args:
            text1: First text
            text2: Second text
            return_probability: If True, return probability; else return binary prediction
        
        Returns:
            Paraphrase probability (0-1) or binary prediction
        """
        # Tokenize
        inputs = self.tokenizer(
            text1,
            text2,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors='pt'
        )
        
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Inference
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
        
        if return_probability:
            # Get probability of paraphrase class
            probs = F.softmax(logits, dim=-1)
            paraphrase_prob = probs[0][1].item()  # Assuming class 1 is paraphrase
            return paraphrase_prob
        else:
            # Binary prediction
            prediction = torch.argmax(logits, dim=-1).item()
            return float(prediction)
    
    def detect_paraphrase_batch(
        self,
        text_pairs: List[Tuple[str, str]],
        batch_size: int = 16
    ) -> np.ndarray:
        """
        Detect paraphrases for multiple text pairs.
        
        Args:
            text_pairs: List of (text1, text2) tuples
            batch_size: Batch size for inference
        
        Returns:
            Array of paraphrase probabilities
        """
        all_probs = []
        
        for i in range(0, len(text_pairs), batch_size):
            batch = text_pairs[i:i + batch_size]
            
            # Separate texts
            texts1 = [pair[0] for pair in batch]
            texts2 = [pair[1] for pair in batch]
            
            # Tokenize batch
            inputs = self.tokenizer(
                texts1,
                texts2,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors='pt'
            )
            
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Inference
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probs = F.softmax(logits, dim=-1)
                paraphrase_probs = probs[:, 1].cpu().numpy()
            
            all_probs.extend(paraphrase_probs)
        
        return np.array(all_probs)
    
    def find_paraphrased_spans(
        self,
        query_sentences: List[str],
        candidate_sentences: List[str],
        threshold: float = 0.7,
        lexical_threshold: float = 0.5
    ) -> List[dict]:
        """
        Find sentences that are paraphrases but not exact matches.
        
        Args:
            query_sentences: List of query sentences
            candidate_sentences: List of candidate sentences
            threshold: Paraphrase probability threshold
            lexical_threshold: Maximum lexical similarity (to filter out exact matches)
        
        Returns:
            List of paraphrase matches with indices and scores
        """
        from difflib import SequenceMatcher
        
        # Create all pairs
        pairs = []
        pair_indices = []
        
        for q_idx, q_sent in enumerate(query_sentences):
            for c_idx, c_sent in enumerate(candidate_sentences):
                # Quick lexical check to exclude near-exact matches
                lexical_sim = SequenceMatcher(None, q_sent.lower(), c_sent.lower()).ratio()
                
                if lexical_sim < lexical_threshold:  # Only check if not too similar lexically
                    pairs.append((q_sent, c_sent))
                    pair_indices.append((q_idx, c_idx, lexical_sim))
        
        if not pairs:
            return []
        
        # Detect paraphrases
        paraphrase_probs = self.detect_paraphrase_batch(pairs)
        
        # Build results
        results = []
        for (q_idx, c_idx, lex_sim), para_prob in zip(pair_indices, paraphrase_probs):
            if para_prob >= threshold:
                results.append({
                    'query_idx': q_idx,
                    'candidate_idx': c_idx,
                    'query_text': query_sentences[q_idx],
                    'candidate_text': candidate_sentences[c_idx],
                    'paraphrase_probability': float(para_prob),
                    'lexical_similarity': lex_sim
                })
        
        # Sort by paraphrase probability
        results.sort(key=lambda x: x['paraphrase_probability'], reverse=True)
        
        return results
    
    def score_paraphrase_candidates(
        self,
        query_text: str,
        candidates: List[dict],
        text_key: str = 'text'
    ) -> List[dict]:
        """
        Add paraphrase scores to candidate matches.
        
        Args:
            query_text: Query text
            candidates: List of candidate dicts
            text_key: Key in dict containing text
        
        Returns:
            Candidates with 'paraphrase_score' added
        """
        if not candidates:
            return []
        
        # Create pairs
        pairs = [(query_text, c[text_key]) for c in candidates]
        
        # Get paraphrase scores
        scores = self.detect_paraphrase_batch(pairs)
        
        # Add to candidates
        for candidate, score in zip(candidates, scores):
            candidate['paraphrase_score'] = float(score)
        
        return candidates


# Global instance (lazy loaded)
_paraphrase_detector = None


def get_paraphrase_detector(model_name: str = 'cross-encoder/quora-distilroberta-base') -> ParaphraseDetector:
    """Get or create global paraphrase detector"""
    global _paraphrase_detector
    
    if _paraphrase_detector is None:
        _paraphrase_detector = ParaphraseDetector(model_name)
    
    return _paraphrase_detector
