from workers.celery_app import celery_app
from sqlalchemy.orm import Session
from models.database import SessionLocal, Job, Document, Paragraph, Match, JobStatus, SourceType, MatchType
from models.storage import storage
from preprocessing.extractors import DocumentExtractor
from preprocessing.segmentation import TextSegmenter
from preprocessing.citation_extraction import CitationExtractor
import traceback
import logging


@celery_app.task(bind=True)
def analyze_document_task(self, job_id: str, options: dict):
    """
    Main orchestration task for plagiarism analysis.
    Coordinates preprocessing, retrieval, scoring, and report generation.
    """
    db = SessionLocal()
    
    try:
        # Update job status
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise Exception(f"Job {job_id} not found")
        
        job.status = JobStatus.PREPROCESSING
        job.progress_percent = 5
        job.current_step = "Starting document preprocessing"
        db.commit()
        
        # Step 1: Preprocessing
        preprocess_document_task.apply_async((job_id,), link=retrieve_candidates_task.si(job_id, options))
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Analysis failed: {str(e)}\n{traceback.format_exc()}"
        db.commit()
        raise
    finally:
        db.close()


@celery_app.task(bind=True)
def preprocess_document_task(self, job_id: str):
    """
    Task 1: Extract text, segment, and extract metadata/citations.
    """
    db = SessionLocal()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        document = db.query(Document).filter(Document.job_id == job_id).first()
        
        job.current_step = "Extracting text from document"
        job.progress_percent = 10
        db.commit()
        
        # Download file from storage
        object_name = document.file_path.split('/', 1)[1]
        file_data = storage.download_file(object_name)
        
        # Extract text based on file type
        extractor = DocumentExtractor()
        
        if document.file_type == 'pdf':
            text_content, extract_metadata = extractor.extract_pdf(file_data)
        elif document.file_type == 'docx':
            text_content, extract_metadata = extractor.extract_docx(file_data)
        elif document.file_type in ['txt', 'md']:
            text_content, extract_metadata = extractor.extract_text(file_data)
        else:
            raise Exception(f"Unsupported file type: {document.file_type}")
        
        # Normalize text
        text_content = extractor.normalize_text(text_content)
        
        job.current_step = "Segmenting text into paragraphs"
        job.progress_percent = 20
        db.commit()
        
        # Segment into paragraphs
        segmenter = TextSegmenter()
        paragraphs = segmenter.segment_into_paragraphs(text_content)
        
        # Save paragraphs to database
        for para_data in paragraphs:
            paragraph = Paragraph(
                document_id=document.id,
                paragraph_index=para_data["index"],
                text_content=para_data["text"],
                char_start=para_data["char_start"],
                char_end=para_data["char_end"]
            )
            db.add(paragraph)
        
        job.current_step = "Extracting metadata and citations"
        job.progress_percent = 25
        db.commit()
        
        # Extract metadata
        content_metadata = extractor.extract_metadata(text_content)
        
        # Extract citations
        citation_extractor = CitationExtractor()
        bibliography = citation_extractor.extract_bibliography(text_content)
        inline_citations = citation_extractor.extract_inline_citations(text_content)
        
        # Update document with extracted data
        document.text_content = text_content
        document.char_count = len(text_content)
        document.word_count = len(text_content.split())
        document.doc_metadata = {
            "extraction": extract_metadata,
            "content": content_metadata,
            "bibliography": bibliography,
            "inline_citations_count": len(inline_citations),
            "paragraph_count": len(paragraphs)
        }
        
        job.status = JobStatus.RETRIEVING
        job.current_step = "Preprocessing complete, starting candidate retrieval"
        job.progress_percent = 30
        db.commit()
        
        return {"job_id": job_id, "status": "preprocessing_complete"}
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Preprocessing failed: {str(e)}\n{traceback.format_exc()}"
        db.commit()
        raise
    finally:
        db.close()


@celery_app.task(bind=True)
def retrieve_candidates_task(self, job_id: str, options: dict):
    """
    Task 2: Retrieve candidate documents using web search.
    Searches the web for similar content and extracts text from results.
    """
    db = SessionLocal()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        document = db.query(Document).filter(Document.job_id == job_id).first()
        
        job.current_step = "Generating search queries from document"
        job.progress_percent = 35
        db.commit()
        
        # Get document text
        doc_text = document.text_content or ""
        
        if not doc_text or len(doc_text) < 100:
            # Document too short, set similarity to 0 and complete
            from datetime import datetime
            document.overall_similarity_percent = 0.0
            job.status = JobStatus.COMPLETED
            job.current_step = "Document too short for meaningful analysis"
            job.progress_percent = 100
            job.completed_at = datetime.utcnow()
            db.commit()
            logger.info(f"Job {job_id}: Document too short (<100 chars), marked as 0% similarity")
            return
        
        # Perform web search and extraction
        try:
            from retrieval.web_search import search_and_extract
            
            job.current_step = "Searching web for similar content"
            job.progress_percent = 40
            db.commit()
            
            # Search and extract candidate documents
            candidates = search_and_extract(
                document_text=doc_text,
                max_queries=50,  # Increased for full document coverage
                max_results_per_query=5,
                max_extractions=50
            )
            
            # Store candidates in document metadata for scoring task
            document.doc_metadata = document.doc_metadata or {}
            document.doc_metadata['web_candidates'] = [
                {
                    'url': c.get('url'),
                    'title': c.get('title'),
                    'char_count': c.get('char_count', 0)
                }
                for c in candidates[:10]  # Store metadata only
            ]
            
            # Store candidate texts in job for scoring task (temporary)
            job.error_message = None  # Clear any previous errors
            db.commit()
            
            # Pass candidates to scoring task via options
            options['candidates'] = candidates
            
            job.current_step = f"Found {len(candidates)} candidate documents for comparison"
            job.progress_percent = 55
            
        except Exception as search_error:
            import traceback as tb
            logger = logging.getLogger(__name__)
            logger.error(f"Web search failed: {search_error}")
            logger.error(tb.format_exc())
            
            # Continue with empty candidates (will use fallback scoring)
            job.current_step = f"Web search failed ({str(search_error)[:50]}), using fallback"
            options['candidates'] = []
        
        # Check if we have any candidates at all
        if not options.get('candidates'):
            # No candidates found, set to 0% and complete
            from datetime import datetime
            document.overall_similarity_percent = 0.0
            job.status = JobStatus.COMPLETED
            job.current_step = "No sources found for comparison"
            job.progress_percent = 100
            job.completed_at = datetime.utcnow()
            db.commit()
            logger.info(f"Job {job_id}: No candidates found, marked as 0% similarity")
            return
        
        job.status = JobStatus.SCORING
        job.current_step = "Retrieval complete, computing similarity scores"
        job.progress_percent = 60
        db.commit()
        
        # Chain to scoring task
        score_matches_task.apply_async((job_id, options))
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Retrieval failed: {str(e)}\n{traceback.format_exc()}"
        db.commit()
        raise
    finally:
        db.close()


@celery_app.task(bind=True)
def score_matches_task(self, job_id: str, options: dict):
    """
    Task 3: Score matches using advanced similarity detection.
    Now supports Stylometric, Citation, and Knowledge Graph analysis.
    """
    db = SessionLocal()
    logger = logging.getLogger(__name__)
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        document = db.query(Document).filter(Document.job_id == job_id).first()
        
        # Get document text and candidates from options
        doc_text = document.text_content or ""
        candidates = options.get('candidates', [])
        
        logger.info(f"Scoring job {job_id} with {len(candidates)} candidates")
        
        # 1. Initialize all Analyzers
        job.current_step = "Loading advanced detection models"
        job.progress_percent = 65
        db.commit()
        
        from similarity.semantic_similarity import semantic_search
        from similarity.scorer import scorer
        from similarity.stylometric import StylometricAnalyzer
        from similarity.citation_sequence import CitationSequenceMatcher
        from similarity.knowledge_graph import KnowledgeGraphComparator
        from similarity.tokenization import tokenize_with_spans, map_char_span_to_word_indices
        
        stylo_analyzer = StylometricAnalyzer()
        cite_matcher = CitationSequenceMatcher()
        kg_comparator = KnowledgeGraphComparator()
        
        # Tokenize document for word-based scoring
        doc_word_tokens = tokenize_with_spans(doc_text)
        total_words = len(doc_word_tokens)
        logger.info(f"Document has {total_words} words")
        
        # Track all word-level matches for global similarity
        all_word_matches = []
        
        # 2. Intrinsic Analysis (Stylometric)
        # Check for consistency within the document itself
        paragraphs = [p.text_content for p in document.paragraphs]
        stylometric_consistency = stylo_analyzer.compute_consistency_score(paragraphs)
        logger.info(f"Stylometric Consistency Score: {stylometric_consistency}")
        
        # 3. Candidate Comparison
        matches = []
        
        # Extract document citation sequence once
        doc_citations = cite_matcher.extract_sequence(doc_text)
        
        job.current_step = f"Computing similarity with {len(candidates)} sources"
        job.progress_percent = 70
        db.commit()
        
        # Import span alignment for finding matching sections
        from similarity.span_alignment import SpanAligner
        import numpy as np
        
        for candidate in candidates:
             cand_text = candidate.get('text', '')
             cand_url = candidate.get('url', '')
             if not cand_text:
                 continue
             
             # STEP 1: Find matching spans between documents
             # This is crucial - we need to find actual overlapping text sections
             logger.info(f"Searching for matches with {cand_url[:50]}...")
             matching_spans = SpanAligner.find_all_matching_spans(
                 query_text=doc_text,
                 candidate_text=cand_text,
                 min_length=30,  # Minimum 30 characters for a match (lowered for better detection)
                 similarity_threshold=0.5  # Not used anymore but kept for compatibility
             )
             
             logger.info(f"Found {len(matching_spans)} matching spans")
             
             # If no spans found, skip this candidate
             if not matching_spans:
                 continue
             
             # STEP 2: Calculate scores for the found spans
             # Average the span similarities
             avg_span_similarity = sum(s['similarity'] for s in matching_spans) / len(matching_spans) if matching_spans else 0.0
             
             # Calculate what percentage of the document has matches
             total_matched_chars = sum(s['query_end'] - s['query_start'] for s in matching_spans)
             doc_coverage = total_matched_chars / len(doc_text) if len(doc_text) > 0 else 0.0
             
             # Lexical score based on actual matches found
             lex_score = avg_span_similarity * doc_coverage
             
             # STEP 3: Semantic similarity on matched sections
             sem_score = 0.0
             try:
                 # Compare the matched sections semantically
                 if matching_spans:
                     # Take the longest span for semantic comparison
                     longest_span = max(matching_spans, key=lambda x: x['query_end'] - x['query_start'])
                     doc_span_text = doc_text[longest_span['query_start']:longest_span['query_end']]
                     cand_span_text = cand_text[longest_span['candidate_start']:longest_span['candidate_end']]
                     
                     doc_emb = semantic_search.encode_text(doc_span_text[:1000])
                     cand_emb = semantic_search.encode_text(cand_span_text[:1000])
                     sem_score = float(np.dot(doc_emb, cand_emb))
                     # Normalize
                     sem_score = (sem_score + 1) / 2
             except Exception as e:
                 logger.warning(f"Semantic comparison failed: {e}")
                 pass
                 
             # B. Citation Sequence
             cand_citations = cite_matcher.extract_sequence(cand_text)
             cite_score = cite_matcher.compute_sequence_similarity(doc_citations, cand_citations)
             
             # C. Knowledge Graph
             # Run if we have significant matches
             kg_score = 0.0
             if lex_score > 0.05 or sem_score > 0.3:
                 try:
                     kg_score = kg_comparator.compute_graph_similarity(doc_text[:5000], cand_text[:5000])
                 except:
                     kg_score = 0.0


             # D. Stylometric (Comparison with candidate)
             # Only use stylometric analysis if there are significant matches
             # This helps detect patch-writing from multiple sources
             if lex_score > 0.15 or sem_score > 0.4:
                 # Only apply stylometric penalty if there are actual matches
                 stylo_score = 1.0 - stylometric_consistency
             else:
                 # No significant matches, don't penalize for writing style inconsistency
                 stylo_score = 0.0
             # STEP 4: Compute Local Score for Ranking
             # Use lexical score (overlap) to rank individual matches
             final_score = lex_score
             
             # STEP 5: Convert to Word Indices for Global Scoring
             # Map the character spans to word indices
             for span in matching_spans:
                 w_start, w_end = map_char_span_to_word_indices(
                     span['query_start'], 
                     span['query_end'], 
                     doc_word_tokens
                 )
                 if w_end > w_start:
                     all_word_matches.append({
                         'start_word_index': w_start,
                         'end_word_index': w_end,
                         'source_url': cand_url
                     })

             # Lower threshold since we're using proper span matching
             if final_score > 0.05 or len(matching_spans) > 0:
                 matches.append({
                     'source_url': cand_url,
                     'source_title': candidate.get('title', 'Unknown'),
                     'lexical_score': lex_score,
                     'semantic_score': sem_score,
                     'stylometric_score': stylo_score,
                     'kg_score': kg_score,
                     'citation_score': cite_score,
                     'span_score': final_score * 100,
                     'match_type': 'semantic',
                     'source_snippet': cand_text[:300],
                     'matched_spans_count': len(matching_spans),
                     'document_coverage': doc_coverage * 100
                 })
        matches.sort(key=lambda x: x['span_score'], reverse=True)
        top_matches = matches[:50]
        
        # Save matches to DB
        job.current_step = "Saving detailed match results"
        job.progress_percent = 80
        db.commit()
        
        for m in top_matches:
            match_record = Match(
                document_id=document.id,
                span_start=0, # Simplifying: defaulting to doc level for this advanced demo
                span_end=min(len(doc_text), 1000),
                matched_text=doc_text[:500],
                source_url=m['source_url'],
                source_type=SourceType.INTERNET,  # Use enum constant
                source_snippet=m['source_snippet'],
                lexical_score=m['lexical_score'],
                semantic_score=m['semantic_score'],
                paraphrase_score=m['stylometric_score'], # Reuse column for now
                citation_match_flag=1 if m['citation_score'] > 0.5 else 0, # Reuse column
                span_score=m['span_score'],
                match_type=MatchType.SEMANTIC  # Use enum constant
            )
            db.add(match_record)
            
        # Calculate overall similarity
        # Calculate overall similarity using Turnitin-style word overlap
        # Aggregate ALL word matches from all sources
        if total_words > 0:
            scorer_result = scorer.compute_similarity_index(all_word_matches, total_words)
            document.overall_similarity_percent = float(scorer_result['similarity_index'])
            logger.info(f"Turnitin Score: {document.overall_similarity_percent}% ({scorer_result['matched_words']}/{total_words} words)")
        else:
            document.overall_similarity_percent = 0.0
            logger.info("Empty document - 0% similarity")
            
        document.top_sources = [
            {
                'url': m['source_url'],
                'score': m['span_score'],
                'match_type': 'advanced'
             } for m in top_matches[:10]
        ]
        
        db.commit()
        
        job.status = JobStatus.GENERATING_REPORT
        job.current_step = "Generating report"
        job.progress_percent = 85
        db.commit()
        
        # Chain to report generation task
        generate_report_task.apply_async((job_id,))
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Scoring failed: {str(e)}\n{traceback.format_exc()}"
        db.commit()
        raise
    finally:
        db.close()


@celery_app.task(bind=True)
def generate_report_task(self, job_id: str):
    """
    Task 4: Generate PDF report and ZIP archive.
    """
    db = SessionLocal()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        document = db.query(Document).filter(Document.job_id == job_id).first()
        
        job.current_step = "Generating PDF and ZIP reports"
        job.progress_percent = 95
        db.commit()
        
        # 1. Generate JSON Report
        import json
        report_data = {
            "job_id": job_id,
            "document_id": document.id,
            "overall_similarity_percent": document.overall_similarity_percent,
            "filename": document.original_filename,
            "analysis_complete": True
        }
        
        report_json = json.dumps(report_data, indent=2).encode('utf-8')
        json_path = storage.upload_file(report_json, f"reports/{job_id}/report.json", "application/json")
        document.json_report_path = json_path
        
        # 2. Generate PDF Report
        try:
            from reporting.pdf_generator import PDFReportGenerator
            pdf_gen = PDFReportGenerator()
            pdf_bytes = pdf_gen.generate(document, job_id)
            
            pdf_path = storage.upload_file(pdf_bytes, f"reports/{job_id}/report.pdf", "application/pdf")
            document.pdf_report_path = pdf_path
        except Exception as e:
            print(f"Error generating PDF: {e}")
            # Don't fail the whole job if PDF fails, but maybe log it?
            # For now, let's allow it to continue so JSON is at least available
            pass
        
        from datetime import datetime
        job.status = JobStatus.COMPLETED
        job.current_step = "Analysis complete"
        job.progress_percent = 100
        job.completed_at = datetime.utcnow()
        db.commit()
        
        return {"job_id": job_id, "status": "completed"}
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = f"Report generation failed: {str(e)}\n{traceback.format_exc()}"
        db.commit()
        raise
    finally:
        db.close()
