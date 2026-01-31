"""
Semantic similarity using sentence-transformers.
Provides dense embeddings for semantic search and similarity scoring.

Optimized for paraphrase detection using advanced BERT models.
"""

from sentence_transformers import SentenceTransformer, util
import numpy as np
from typing import List, Tuple, Optional
import torch
import os
import logging

logger = logging.getLogger(__name__)


class SemanticSimilarity:
    """
    Semantic similarity using sentence-transformers.
    
    Available models optimized for different use cases:
    - 'paraphrase-MiniLM-L6-v2': Best for paraphrase detection (default, 384 dim, 80MB)
    - 'paraphrase-mpnet-base-v2': Higher quality paraphrase detection (768 dim, 420MB)
    - 'all-mpnet-base-v2': Best overall quality, slower (768 dim, 420MB)
    - 'all-MiniLM-L6-v2': Good balance (384 dim, 80MB)
    - 'all-MiniLM-L12-v2': Better quality, medium speed (384 dim, 120MB)
    
    For English paraphrase detection, use 'paraphrase-MiniLM-L6-v2' or 'paraphrase-mpnet-base-v2'
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize semantic similarity model.
        
        Args:
            model_name: Model to use. If None, uses SEMANTIC_MODEL env var or default.
        """
        # Available models optimized for paraphrase detection
        self.available_models = {
            'paraphrase-mini': 'sentence-transformers/paraphrase-MiniLM-L6-v2',
            'paraphrase-mpnet': 'sentence-transformers/paraphrase-mpnet-base-v2',
            'mpnet': 'sentence-transformers/all-mpnet-base-v2',
            'minilm-l6': 'sentence-transformers/all-MiniLM-L6-v2',
            'minilm-l12': 'sentence-transformers/all-MiniLM-L12-v2',
        }
        
        # Determine which model to use
        if model_name:
            self.model_name = model_name
        else:
            # Check environment variable
            env_model = os.getenv('SEMANTIC_MODEL', 'paraphrase-mini')
            self.model_name = self.available_models.get(env_model, env_model)
        
        # If short name provided, expand to full model name
        if self.model_name in self.available_models:
            self.model_name = self.available_models[self.model_name]
        
        try:
            # Check if CUDA is available
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            logger.info(f"Loading semantic model {self.model_name} on {self.device}...")
            
            self.model = SentenceTransformer(self.model_name, device=self.device)
            logger.info(f"Model loaded successfully: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_name}: {e}")
            # Fallback to lightweight model
            try:
                logger.info("Attempting fallback to paraphrase-MiniLM-L6-v2...")
                self.model_name = 'sentence-transformers/paraphrase-MiniLM-L6-v2'
                self.model = SentenceTransformer(self.model_name, device=self.device)
                logger.info("Fallback model loaded successfully")
            except Exception as e2:
                logger.error(f"Fallback model also failed: {e2}")
                raise e2
    
    def encode_text(
        self,
        texts: List[str],
        batch_size: int = 32,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Encode texts into dense embeddings.
        
        Args:
            texts: List of text strings
            batch_size: Batch size for encoding
            normalize: Whether to L2 normalize embeddings
        
        Returns:
            numpy array of shape (len(texts), embedding_dim)
        """
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=normalize,
            show_progress_bar=len(texts) > 100
        )
        
        return embeddings
    
    def compute_similarity(
        self,
        query_embedding: np.ndarray,
        candidate_embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Compute cosine similarity between query and candidates.
        
        Args:
            query_embedding: Single embedding vector
            candidate_embeddings: Array of candidate embeddings
        
        Returns:
            Array of similarity scores (cosine similarity, range [-1, 1])
        """
        # Convert to torch tensors
        query_tensor = torch.from_numpy(query_embedding).to(self.device)
        candidate_tensor = torch.from_numpy(candidate_embeddings).to(self.device)
        
        # Compute cosine similarity
        similarities = util.cos_sim(query_tensor, candidate_tensor)
        
        return similarities.cpu().numpy().flatten()
    
    def find_most_similar(
        self,
        query_text: str,
        candidate_texts: List[str],
        top_k: int = 10,
        threshold: float = 0.5
    ) -> List[Tuple[int, float, str]]:
        """
        Find most similar candidates to query.
        
        Args:
            query_text: Query text
            candidate_texts: List of candidate texts
            top_k: Number of top results to return
            threshold: Minimum similarity threshold
        
        Returns:
            List of (index, similarity_score, text) tuples
        """
        # Encode texts
        query_emb = self.model.encode(query_text, convert_to_numpy=True)
        candidate_embs = self.encode_text(candidate_texts)
        
        # Compute similarities
        similarities = self.compute_similarity(query_emb, candidate_embs)
        
        # Filter by threshold and sort
        results = [
            (idx, float(sim), candidate_texts[idx])
            for idx, sim in enumerate(similarities)
            if sim >= threshold
        ]
        
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results[:top_k]
    
    def semantic_search(
        self,
        query_embeddings: np.ndarray,
        corpus_embeddings: np.ndarray,
        top_k: int = 5
    ) -> List[List[dict]]:
        """
        Perform semantic search using pre-computed embeddings.
        
        Args:
            query_embeddings: Query embeddings (n_queries, embedding_dim)
            corpus_embeddings: Corpus embeddings (n_docs, embedding_dim)
            top_k: Number of top results per query
        
        Returns:
            List of lists containing top-k results for each query
            Each result is a dict with keys: corpus_id, score
        """
        # Convert to tensors
        query_tensor = torch.from_numpy(query_embeddings).to(self.device)
        corpus_tensor = torch.from_numpy(corpus_embeddings).to(self.device)
        
        # Compute all pairwise similarities
        similarities = util.cos_sim(query_tensor, corpus_tensor)
        
        results = []
        for query_idx in range(len(query_embeddings)):
            # Get top-k for this query
            top_results = torch.topk(similarities[query_idx], k=min(top_k, len(corpus_embeddings)))
            
            query_results = [
                {
                    'corpus_id': int(corpus_id),
                    'score': float(score)
                }
                for score, corpus_id in zip(top_results.values, top_results.indices)
            ]
            
            results.append(query_results)
        
        return results
    
    def batch_encode_paragraphs(
        self,
        paragraphs: List[dict],
        text_key: str = 'text'
    ) -> List[dict]:
        """
        Encode a list of paragraph dicts and add embeddings to them.
        
        Args:
            paragraphs: List of paragraph dicts with text content
            text_key: Key in dict containing text
        
        Returns:
            Updated paragraphs with 'embedding' key added
        """
        texts = [p[text_key] for p in paragraphs]
        embeddings = self.encode_text(texts)
        
        for paragraph, embedding in zip(paragraphs, embeddings):
            paragraph['embedding'] = embedding
        
        return paragraphs


# Global instance
try:
    semantic_search = SemanticSimilarity()
except Exception as e:
    import logging
    logging.getLogger(__name__).error(f"Failed to initialize global semantic model: {e}")
    semantic_search = None
