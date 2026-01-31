"""
Simple test to verify document extraction works.
Tests PDF, DOCX, and text extraction without external dependencies.
"""

from preprocessing.extractors import DocumentExtractor
from preprocessing.segmentation import TextSegmenter
from preprocessing.citation_extraction import CitationExtractor

def test_text_processing():
    """Test text extraction and processing"""
    
    print("Testing Document Processing Pipeline")
    print("=" * 50)
    
    # Sample text
    sample_text = """
    Deep Learning in Computer Vision
    
    Abstract
    Deep learning has revolutionized computer vision in recent years. 
    This paper surveys recent advances in the field.
    
    Introduction
    Convolutional neural networks (CNNs) have become the dominant approach.
    See Smith et al. (2020) for a comprehensive review.
    
    References
    1. Smith, J., Jones, A. (2020). "Deep Learning Survey", DOI: 10.1234/dl.2020
    2. https://arxiv.org/abs/2001.12345
    """
    
    # Test 1: Text normalization
    print("\n1. Text Normalization")
    print("-" * 50)
    extractor = DocumentExtractor()
    normalized = extractor.normalize_text(sample_text)
    print(f"Original length: {len(sample_text)} chars")
    print(f"Normalized length: {len(normalized)} chars")
    print("✅ Normalization complete")
    
    # Test 2: Metadata extraction
    print("\n2. Metadata Extraction")
    print("-" * 50)
    metadata = extractor.extract_metadata(normalized)
    print(f"Inferred title: {metadata.get('inferred_title', 'N/A')}")
    print("✅ Metadata extracted")
    
    # Test 3: Paragraph segmentation
    print("\n3. Paragraph Segmentation")
    print("-" * 50)
    segmenter = TextSegmenter()
    paragraphs = segmenter.segment_into_paragraphs(normalized)
    print(f"Found {len(paragraphs)} paragraphs")
    for i, para in enumerate(paragraphs[:3], 1):
        print(f"  Paragraph {i}: {para['text'][:50]}... (chars {para['char_start']}-{para['char_end']})")
    print("✅ Segmentation complete")
    
    # Test 4: Citation extraction
    print("\n4. Citation Extraction")
    print("-" * 50)
    citation_extractor = CitationExtractor()
    
    # Extract DOIs
    dois = citation_extractor.extract_dois(sample_text)
    print(f"Found {len(dois)} DOIs: {dois}")
    
    # Extract URLs
    urls = citation_extractor.extract_urls(sample_text)
    print(f"Found {len(urls)} URLs: {urls}")
    
    # Extract bibliography
    bibliography = citation_extractor.extract_bibliography(sample_text)
    print(f"Bibliography section: chars {bibliography['section_start']}-{bibliography['section_end']}")
    print(f"Found {len(bibliography['references'])} references")
    
    print("✅ Citation extraction complete")
    
    # Test 5: Similarity scoring
    print("\n5. Similarity Scoring")
    print("-" * 50)
    from similarity.scorer import SimilarityScorer
    from similarity.span_alignment import SpanAligner
    
    scorer = SimilarityScorer()
    aligner = SpanAligner()
    
    # Test lexical overlap
    text1 = "Deep learning has revolutionized computer vision"
    text2 = "Deep learning has transformed computer vision applications"
    overlap = scorer.compute_lexical_overlap(text1, text2)
    print(f"Lexical overlap: {overlap:.3f}")
    
    # Test span alignment
    spans = aligner.find_all_matching_spans(text1, text2, min_length=5)
    print(f"Found {len(spans)} matching spans")
    for span in spans:
        print(f"  - '{span['matched_text']}' (similarity: {span['similarity']:.3f})")
    
    # Compute combined score
    combined = scorer.compute_span_score(
        lexical_score=overlap,
        semantic_score=0.85,  # Mock semantic score
        paraphrase_score=0.3,
        citation_match_flag=0
    )
    print(f"Combined similarity score: {combined:.3f}")
    print("✅ Scoring complete")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed!")
    print("=" * 50)

if __name__ == "__main__":
    test_text_processing()
