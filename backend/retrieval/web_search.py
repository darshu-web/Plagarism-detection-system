"""
Web search and content extraction for plagiarism detection.
Uses SearXNG meta-search engine exclusively for comprehensive coverage.
"""

from typing import List, Dict, Optional
import logging
import time
import random
import os
import trafilatura
import requests
from urllib.parse import urlparse
from retrieval.vector_store import get_vector_store

logger = logging.getLogger(__name__)


class WebSearcher:
    """
    Web search using SearXNG meta-search aggregator exclusively.
    SearXNG aggregates results from Google, Bing, Wikipedia, and academic sources.
    """
    
    def __init__(self, searxng_url: str = None):
        """
        Initialize SearXNG searcher.
        
        Args:
            searxng_url: SearXNG instance URL (default: from SEARXNG_URL env or http://localhost:8888)
        """
        self.searxng_url = searxng_url or os.getenv('SEARXNG_URL', 'http://localhost:8888')
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15"
        ]
    
    def search_searxng(self, query: str, max_results: int = 10, retry_count: int = 3) -> List[Dict]:
        """
        Search using SearXNG meta-search engine.
        
        SearXNG aggregates results from Google, Bing, Wikipedia, DuckDuckGo, and academic sources.
        Returns JSON format results with no rate limits.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            retry_count: Number of retry attempts on failure
            
        Returns:
            List of search results with title, url, snippet, source_type, and engine
        """
        for attempt in range(retry_count):
            try:
                # Add exponential backoff delay between retries
                if attempt > 0:
                    delay = 2 ** attempt
                    logger.info(f"SearXNG retry {attempt}/{retry_count} after {delay}s")
                    time.sleep(delay)
                
                # Call SearXNG API
                response = requests.get(
                    f"{self.searxng_url}/search",
                    params={
                        "q": query,
                        "format": "json",
                        "categories": "general,science",
                        "language": "en"
                    },
                    headers={"User-Agent": random.choice(self.user_agents)},
                    timeout=100  # Extended timeout - SearXNG aggregates multiple engines
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get('results', [])
                    
                    return [
                        {
                            'title': r.get('title', ''),
                            'url': r.get('url', ''),
                            'snippet': r.get('content', ''),
                            'source_type': 'searxng',
                            'engine': r.get('engine', 'unknown')
                        }
                        for r in results[:max_results]
                    ]
                else:
                    logger.warning(f"SearXNG returned status {response.status_code}")
                    
            except Exception as e:
                if attempt == retry_count - 1:
                    logger.error(f"SearXNG search failed after {retry_count} attempts for '{query[:50]}...': {e}")
                    # Return empty list instead of raising - allow system to continue
                    return []
                else:
                    logger.warning(f"SearXNG attempt {attempt + 1} failed: {e}")
        
        return []

    def search_multiple_queries(self, queries: List[str], max_results_per_query: int = 5) -> List[Dict]:
        """
        Search multiple queries using SearXNG and deduplicate results.
        
        Args:
            queries: List of search queries
            max_results_per_query: Max results per query
            
        Returns:
            Combined list of unique search results
        """
        all_results = []
        seen_urls = set()
        
        # Limit queries to avoid overload (reduced from 30 to 15 for faster processing)
        if len(queries) > 15:
            queries = queries[:15]
        
        logger.info(f"SearXNG search: {len(queries)} queries")
        
        for query in queries:
            try:
                results = self.search_searxng(query, max_results=max_results_per_query)
                for r in results:
                    if r['url'] not in seen_urls:
                        all_results.append(r)
                        seen_urls.add(r['url'])
            except Exception as e:
                logger.warning(f"SearXNG search failed for query '{query[:50]}...': {e}")
        
        logger.info(f"SearXNG search results: {len(all_results)} total unique results")
        
        return all_results



class ContentExtractor:
    """
    Extract clean text using Trafilatura for content extraction.
    Enhanced with source quality ranking.
    """
    
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        
    def rank_source_quality(self, source: Dict) -> float:
        """
        Calculate quality score for a source.
        
        Args:
            source: Dict with 'url', 'char_count', etc.
            
        Returns:
            Quality score (higher = better)
        """
        score = 0.0
        url = source.get('url', '')
        
        # Parse domain
        domain = urlparse(url).netloc.lower()
        
        # Domain authority scoring
        if '.edu' in domain:
            score += 3.0  # Educational institutions
        if '.gov' in domain:
            score += 3.0  # Government sites
        if 'wikipedia.org' in domain:
            score += 2.5  # Wikipedia (high trust)
        if any(journal in domain for journal in ['ieee.org', 'acm.org', 'springer.com', 'sciencedirect.com', 'jstor.org']):
            score += 2.5  # Academic journals
        if '.org' in domain:
            score += 1.0  # Non-profit organizations
        
        # Content length scoring (prefer substantial content)
        char_count = source.get('char_count', 0)
        if char_count > 2000:
            score += 2.0
        elif char_count > 1000:
            score += 1.0
        elif char_count > 500:
            score += 0.5
        
        # Source type bonus
        source_type = source.get('source_type', '')
        if source_type == 'searxng':
            score += 1.0  # SearXNG aggregation (includes Wikipedia, Google, Bing, etc.)
        
        # Engine-specific bonuses (SearXNG provides engine info)
        engine = source.get('engine', '')
        if engine in ['google', 'bing', 'wikipedia']:
            score += 0.5
        
        return score
    
    def extract_from_multiple(self, results: List[Dict], max_extractions: int = 50) -> List[Dict]:
        """
        Parallel extraction of content from search results.
        Enhanced with quality-based prioritization.
        
        Args:
            results: List of search results
            max_extractions: Maximum number of sources to extract (default 50)
            
        Returns:
            List of extracted content with quality ranking
        """
        # Filter valid URLs
        targets = []
        for r in results:
            if r.get('url'):
                targets.append(r)
        
        # Rank by quality before extraction
        # Assign preliminary scores based on available metadata
        for target in targets:
            # Estimate char_count from snippet if not available
            if 'char_count' not in target and 'snippet' in target:
                target['char_count'] = len(target.get('snippet', '')) * 10  # Rough estimate
            target['_quality_score'] = self.rank_source_quality(target)
        
        # Sort by quality score descending
        targets.sort(key=lambda x: x.get('_quality_score', 0), reverse=True)
        
        # Limit extraction count to top quality sources
        targets = targets[:max_extractions]
        
        # Extract content using Trafilatura (reliable and simple)
        final_results = []
        
        for result in targets:
            url = result['url']
            
            # Extract text content
            text = self._extract_text(url)
                
            if text:
                result['text'] = text
                result['char_count'] = len(text)
                # Recalculate quality score with actual content length
                result['quality_score'] = self.rank_source_quality(result)
                final_results.append(result)
        
        # Final sort by quality with actual content
        final_results.sort(key=lambda x: x.get('quality_score', 0), reverse=True)
        
        # Store in vector database for semantic search
        try:
            vector_store = get_vector_store()
            texts = [r['text'] for r in final_results]
            urls = [r['url'] for r in final_results]
            metadatas = [
                {
                    'title': r.get('title', ''),
                    'source_type': r.get('source_type', ''),
                    'engine': r.get('engine', ''),
                    'quality_score': r.get('quality_score', 0)
                }
                for r in final_results
            ]
            vector_store.add_sources(texts, urls, metadatas)
            logger.info(f"Stored {len(final_results)} sources in vector database")
        except Exception as e:
            logger.warning(f"Failed to store sources in vector DB: {e}")
        
        # Enforce strict 50-source limit
        return final_results[:max_extractions]

    def _extract_text(self, url: str) -> Optional[str]:
        """
        Extract text content from URL using Trafilatura.
        
        Args:
            url: Web page URL
            
        Returns:
            Extracted text content or None if extraction fails
        """
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(downloaded, include_comments=False, include_tables=True)
                if text and len(text) > 100:
                    return text
        except Exception as e:
            logger.debug(f"Failed to extract from {url}: {e}")
        return None


# Helper function (kept for compatibility)
def generate_search_queries(document_text: str, max_queries: int = 30) -> List[str]:
    """
    Generate search queries from document text using sliding window.
    """
    if not document_text:
        return []
        
    text = document_text.replace('e.g.', 'e_g_').replace('i.e.', 'i_e_')
    sentences = [s.strip() for s in text.replace('\n', ' ').split('. ') if len(s.strip()) > 20]
    
    if not sentences:
        return [document_text[:200]]
    
    queries = []
    window_size = 4
    stride = 3
    
    for i in range(0, len(sentences), stride):
        window = sentences[i : i + window_size]
        if not window:
            break
            
        valid_sentences = [s for s in window if len(s) > 50 and len(s) < 400]
        
        if valid_sentences:
            valid_sentences.sort(key=len, reverse=True)
            candidate = valid_sentences[0]
        elif window:
            window.sort(key=len, reverse=True)
            candidate = window[0]
        else:
            continue
            
        words = candidate.split()
        if len(words) > 30:
            start = max(0, (len(words) - 30) // 2)
            candidate = ' '.join(words[start : start+30])
        
        queries.append(candidate)
        
    seen = set()
    final_queries = []
    for q in queries:
        if q not in seen:
            final_queries.append(q)
            seen.add(q)
    
    if len(final_queries) > max_queries:
        step = len(final_queries) / max_queries
        sampled_indices = [int(i * step) for i in range(max_queries)]
        final_queries = [final_queries[i] for i in sampled_indices]
        
    return final_queries


def search_and_extract(
    document_text: str,
    max_queries: int = 30,
    max_results_per_query: int = 5,
    max_extractions: int = 50
) -> List[Dict]:
    """
    All-in-one function: generate queries, search, and extract content using SearXNG.
    
    Optimized for high-quality source retrieval with 50-source limit.
    Prioritizes educational, governmental, and Wikipedia sources via SearXNG aggregation.
    
    Args:
        document_text: Text to analyze
        max_queries: Maximum search queries to generate
        max_results_per_query: Results per query  
        max_extractions: Maximum sources to extract (enforced at 50)
        
    Returns:
        List of high-quality extracted sources, sorted by relevance and authority
    """
    # Enforce 50-source limit
    max_extractions = min(max_extractions, 50)
    
    queries = generate_search_queries(document_text, max_queries)
    if not queries:
        return []
    
    logger.info(f"Generated {len(queries)} search queries")
    
    searcher = WebSearcher()
    results = searcher.search_multiple_queries(queries, max_results_per_query)
    
    logger.info(f"Retrieved {len(results)} search results")
    
    extractor = ContentExtractor()
    candidates = extractor.extract_from_multiple(results, max_extractions)
    
    logger.info(f"Extracted {len(candidates)} high-quality sources")
    
    return candidates
