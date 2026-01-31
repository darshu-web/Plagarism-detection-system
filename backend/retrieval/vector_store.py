"""
ChromaDB Vector Store for Semantic Plagiarism Detection.
Stores SBERT embeddings of web sources for semantic similarity search.
"""

from typing import List, Dict, Optional
import logging
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Manage ChromaDB vector storage for web-scraped sources.
    Uses paraphrase-multilingual-MiniLM-L12-v2 for cross-lingual semantic search.
    """
    
    def __init__(self, persist_directory: str = "./data/plagiarism_db"):
        """
        Initialize ChromaDB persistent client.
        
        Args:
            persist_directory: Path to store ChromaDB data
        """
        self.persist_directory = persist_directory
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="web_sources",
            metadata={"description": "Web sources for plagiarism detection"}
        )
        
        # Initialize SBERT multilingual model
        logger.info("Loading multilingual SBERT model...")
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        logger.info("SBERT model loaded successfully")
    
    def add_sources(
        self,
        texts: List[str],
        urls: List[str],
        metadatas: Optional[List[Dict]] = None
    ) -> None:
        """
        Store SBERT embeddings of web sources.
        
        Args:
            texts: List of extracted text content
            urls: List of source URLs
            metadatas: Optional list of metadata dicts (title, source_type, etc.)
        """
        if not texts or not urls:
            logger.warning("No texts or URLs provided to add_sources")
            return
        
        if len(texts) != len(urls):
            logger.error(f"Mismatch: {len(texts)} texts but {len(urls)} URLs")
            return
        
        # Generate embeddings
        logger.info(f"Generating embeddings for {len(texts)} sources...")
        embeddings = self.model.encode(texts, show_progress_bar=True).tolist()
        
        # Generate IDs (hash of URL)
        ids = [f"src_{hash(url) % (10 ** 8)}" for url in urls]
        
        # Prepare metadatas
        if metadatas is None:
            metadatas = [{"url": url} for url in urls]
        else:
            # Ensure URL is in metadata
            for i, meta in enumerate(metadatas):
                meta["url"] = urls[i]
        
        # Add to collection
        try:
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(texts)} sources to vector store")
        except Exception as e:
            logger.error(f"Failed to add sources to ChromaDB: {e}")
    
    def search_semantic(
        self,
        query_text: str,
        n_results: int = 3,
        min_similarity: float = 0.5
    ) -> List[Dict]:
        """
        Search for semantically similar sources (Turnitin-style).
        
        Args:
            query_text: Text to search for (student sentence/paragraph)
            n_results: Number of results to return
            min_similarity: Minimum cosine similarity threshold (0-1)
            
        Returns:
            List of dicts with keys: text, url, similarity, metadata
        """
        if not query_text:
            return []
        
        # Generate query embedding
        query_vector = self.model.encode([query_text]).tolist()
        
        # Search in ChromaDB
        try:
            results = self.collection.query(
                query_embeddings=query_vector,
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Convert to structured format
            matches = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    # ChromaDB returns L2 distance, convert to cosine similarity
                    # For normalized vectors: similarity ≈ 1 - (distance² / 4)
                    distance = results['distances'][0][i]
                    similarity = max(0.0, 1.0 - (distance ** 2) / 4)
                    
                    if similarity >= min_similarity:
                        matches.append({
                            'text': doc,
                            'url': results['metadatas'][0][i].get('url', ''),
                            'similarity': round(similarity, 4),
                            'metadata': results['metadatas'][0][i]
                        })
            
            logger.info(f"Found {len(matches)} semantic matches (similarity >= {min_similarity})")
            return matches
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []
    
    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the vector store.
        
        Returns:
            Dict with count, total sources, etc.
        """
        try:
            count = self.collection.count()
            return {
                'total_sources': count,
                'collection_name': self.collection.name,
                'persist_directory': self.persist_directory
            }
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return {'total_sources': 0}
    
    def clear_collection(self) -> None:
        """
        Clear all sources from the collection (use with caution).
        """
        try:
            self.client.delete_collection(name="web_sources")
            self.collection = self.client.create_collection(
                name="web_sources",
                metadata={"description": "Web sources for plagiarism detection"}
            )
            logger.info("Vector store cleared")
        except Exception as e:
            logger.error(f"Failed to clear collection: {e}")


# Global instance
_vector_store = None

def get_vector_store() -> VectorStore:
    """
    Get or create global VectorStore instance (singleton pattern).
    """
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
