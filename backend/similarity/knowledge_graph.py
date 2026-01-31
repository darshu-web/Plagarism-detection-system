import textacy
import networkx as nx
import spacy
from typing import List, Tuple, Dict, Set
import logging

logger = logging.getLogger(__name__)


class KnowledgeGraphComparator:
    """
    Advanced knowledge graph-based structural plagiarism detection.
    
    Features:
    - SVO triple extraction using textacy
    - Graph edit distance computation
    - Weighted edge comparison with semantic similarity
    - Multiple structural similarity metrics
    """
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            import en_core_web_sm
            self.nlp = en_core_web_sm.load()
            
    def build_graph(self, text: str) -> nx.DiGraph:
        """
        Build a semantic graph from text using SVO triples.
        
        Args:
            text: Input text
            
        Returns:
            Directed graph with entities as nodes and verbs as edge labels
        """
        doc = self.nlp(text)
        graph = nx.DiGraph()
        
        # Extract Subject-Verb-Object triples
        # Textacy 0.13.0+ syntax
        try:
             import textacy.extract.triples
             triples = list(textacy.extract.triples.subject_verb_object_triples(doc))
        except ImportError:
             # Fallback or different version
             try:
                 triples = list(textacy.extract.subject_verb_object_triples(doc))
             except:
                 triples = []

        for (subj, verb, obj) in triples:
            s_text = subj.text.lower().strip()
            o_text = obj.text.lower().strip()
            v_text = verb.text.lower().strip()
            
            # Only add if meaningful
            if len(s_text) > 1 and len(o_text) > 1 and len(v_text) > 1:
                graph.add_node(s_text, type="entity")
                graph.add_node(o_text, type="entity")
                graph.add_edge(s_text, o_text, relation=v_text)
            
        return graph
    
    def compute_edge_similarity(self, edge1: Tuple, edge2: Tuple) -> float:
        """
        Compute semantic similarity between two edges.
        
        Args:
            edge1: (source, target, relation_dict)
            edge2: (source, target, relation_dict)
            
        Returns:
            Similarity score [0, 1]
        """
        s1, t1, r1 = edge1
        s2, t2, r2 = edge2
        
        # Simple string matching for entities
        source_match = 1.0 if s1 == s2 else 0.0
        target_match = 1.0 if t1 == t2 else 0.0
        
        # Relation similarity (could be enhanced with WordNet)
        rel1 = r1.get('relation', '')
        rel2 = r2.get('relation', '')
        relation_match = 1.0 if rel1 == rel2 else 0.0
        
        # Average similarity
        return (source_match + target_match + relation_match) / 3.0
    
    def compute_graph_edit_distance(self, g1: nx.DiGraph, g2: nx.DiGraph) -> float:
        """
        Compute normalized graph edit distance.
        
        Returns:
            Normalized distance [0, 1], where 0 = identical, 1 = completely different
        """
        if g1.number_of_nodes() == 0 and g2.number_of_nodes() == 0:
            return 0.0
        
        if g1.number_of_nodes() == 0 or g2.number_of_nodes() == 0:
            return 1.0
        
        # Simple approximation: count node and edge differences
        nodes1 = set(g1.nodes())
        nodes2 = set(g2.nodes())
        
        edges1 = set((u, v, g1[u][v].get('relation', '')) for u, v in g1.edges())
        edges2 = set((u, v, g2[u][v].get('relation', '')) for u, v in g2.edges())
        
        # Node differences
        node_union = len(nodes1 | nodes2)
        node_intersection = len(nodes1 & nodes2)
        
        # Edge differences
        edge_union = len(edges1 | edges2)
        edge_intersection = len(edges1 & edges2)
        
        # Weighted combination
        if node_union == 0 and edge_union == 0:
            return 0.0
        
        node_sim = node_intersection / node_union if node_union > 0 else 0
        edge_sim = edge_intersection / edge_union if edge_union > 0 else 0
        
        # Average similarity
        similarity = (node_sim + edge_sim) / 2.0
        
        # Return distance (1 - similarity)
        return 1.0 - similarity
    
    def find_common_subgraphs(self, g1: nx.DiGraph, g2: nx.DiGraph) -> List[Set[Tuple]]:
        """
        Find common structural patterns (subgraphs) between two graphs.
        
        Returns:
            List of common edge sets
        """
        edges1 = set((u, v, g1[u][v].get('relation', '')) for u, v in g1.edges())
        edges2 = set((u, v, g2[u][v].get('relation', '')) for u, v in g2.edges())
        
        # Find common edges
        common_edges = edges1 & edges2
        
        if not common_edges:
            return []
        
        # Group into connected components
        # For simplicity, return all common edges as one subgraph
        return [common_edges]
    
    def compute_centrality_similarity(self, g1: nx.DiGraph, g2: nx.DiGraph) -> float:
        """
        Compare graphs based on node centrality measures.
        
        Returns:
            Similarity score [0, 1]
        """
        if g1.number_of_nodes() == 0 or g2.number_of_nodes() == 0:
            return 0.0
        
        try:
            # Compute degree centrality
            cent1 = nx.degree_centrality(g1)
            cent2 = nx.degree_centrality(g2)
            
            # Find common nodes
            common_nodes = set(cent1.keys()) & set(cent2.keys())
            
            if not common_nodes:
                return 0.0
            
            # Compare centrality values for common nodes
            similarities = []
            for node in common_nodes:
                c1 = cent1[node]
                c2 = cent2[node]
                sim = 1.0 - abs(c1 - c2)  # Closer centrality = higher similarity
                similarities.append(sim)
            
            return sum(similarities) / len(similarities) if similarities else 0.0
        except:
            return 0.0
        
    def compute_graph_similarity(self, text1: str, text2: str) -> float:
        """
        Compute overall similarity between graphs of two texts.
        
        Uses multiple metrics for robust comparison.
        
        Returns:
            Similarity score [0, 1]
        """
        g1 = self.build_graph(text1)
        g2 = self.build_graph(text2)
        
        if g1.number_of_edges() == 0 or g2.number_of_edges() == 0:
            return 0.0
        
        # Metric 1: Edge overlap (Jaccard coefficient)
        edges1 = set(
            (u, v, g1[u][v]['relation']) 
            for u, v in g1.edges()
        )
        edges2 = set(
            (u, v, g2[u][v]['relation']) 
            for u, v in g2.edges()
        )
        
        intersection = len(edges1.intersection(edges2))
        union = len(edges1.union(edges2))
        
        edge_overlap = intersection / union if union > 0 else 0.0
        
        # Metric 2: Node overlap
        nodes1 = set(g1.nodes())
        nodes2 = set(g2.nodes())
        
        node_intersection = len(nodes1 & nodes2)
        node_union = len(nodes1 | nodes2)
        
        node_overlap = node_intersection / node_union if node_union > 0 else 0.0
        
        # Metric 3: Graph edit distance (inverse for similarity)
        ged = self.compute_graph_edit_distance(g1, g2)
        ged_similarity = 1.0 - ged
        
        # Metric 4: Centrality similarity
        centrality_sim = self.compute_centrality_similarity(g1, g2)
        
        # Weighted combination of metrics
        # Edge overlap is most important for structural plagiarism
        similarity = (
            0.40 * edge_overlap +
            0.25 * node_overlap +
            0.20 * ged_similarity +
            0.15 * centrality_sim
        )
        
        return max(0.0, min(1.0, similarity))
    
    def analyze_structural_similarity(self, text1: str, text2: str) -> Dict:
        """
        Comprehensive structural similarity analysis.
        
        Args:
            text1: First document text
            text2: Second document text
            
        Returns:
            Dict with detailed analysis metrics
        """
        g1 = self.build_graph(text1)
        g2 = self.build_graph(text2)
        
        overall_sim = self.compute_graph_similarity(text1, text2)
        ged = self.compute_graph_edit_distance(g1, g2)
        common = self.find_common_subgraphs(g1, g2)
        centrality_sim = self.compute_centrality_similarity(g1, g2)
        
        return {
            'overall_similarity': overall_sim,
            'graph_edit_distance': ged,
            'num_triples_1': g1.number_of_edges(),
            'num_triples_2': g2.number_of_edges(),
            'num_entities_1': g1.number_of_nodes(),
            'num_entities_2': g2.number_of_nodes(),
            'common_subgraphs': len(common),
            'centrality_similarity': centrality_sim,
            'is_suspicious': overall_sim > 0.65  # Threshold for structural plagiarism
        }

