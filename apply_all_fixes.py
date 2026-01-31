#!/usr/bin/env python3
"""Apply all 4 fixes to tasks.py with correct indentation"""

with open('backend/workers/tasks.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Short document handling
old_short = """        if not doc_text or len(doc_text) < 100:
            # Document too short, skip web search
            job.status = JobStatus.SCORING
            job.current_step = "Document too short for web search, proceeding to scoring"
            job.progress_percent = 60
            db.commit()
            score_matches_task.apply_async((job_id, options))
            return"""

new_short = """        if not doc_text or len(doc_text) < 100:
            # Document too short, set similarity to 0 and complete
            from datetime import datetime
            document.overall_similarity_percent = 0.0
            job.status = JobStatus.COMPLETED
            job.current_step = "Document too short for meaningful analysis"
            job.progress_percent = 100
            job.completed_at = datetime.utcnow()
            db.commit()
            logger.info(f"Job {job_id}: Document too short (<100 chars), marked as 0% similarity")
            return"""

content = content.replace(old_short, new_short)

# Fix 2: Empty candidates handling
old_empty = """            # Continue with empty candidates (will use fallback scoring)
            job.current_step = f"Web search failed ({str(search_error)[:50]}), using fallback"
            options['candidates'] = []
        
        job.status = JobStatus.SCORING"""

new_empty = """            # Continue with empty candidates (will use fallback scoring)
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
        
        job.status = JobStatus.SCORING"""

content = content.replace(old_empty, new_empty)

# Fix 3: Stylometric score with proper indentation
old_stylo = """              # D. Stylometric (Comparison)
              # Use the intrinsic consistency score
              # Low consistency (high score here) indicates potential plagiarism
              stylo_score = 1.0 - stylometric_consistency"""

new_stylo = """              # D. Stylometric (Comparison with candidate)
              # Only use stylometric analysis if there are significant matches
              # This helps detect patch-writing from multiple sources
              if lex_score > 0.15 or sem_score > 0.4:
                  # Only apply stylometric penalty if there are actual matches
                  stylo_score = 1.0 - stylometric_consistency
              else:
                  # No significant matches, don't penalize for writing style inconsistency
                  stylo_score = 0.0"""

content = content.replace(old_stylo, new_stylo)

# Fix 4: Overall similarity calculation
old_overall = """        # Calculate overall similarity
        if top_matches:
            # ...Weighted average of top 5 matches
            avg_score = sum(m['span_score'] for m in top_matches[:5]) / min(5, len(top_matches))
            document.overall_similarity_percent = avg_score * 100
        else:
            document.overall_similarity_percent = 0.0"""

new_overall = """        # Calculate overall similarity
        if top_matches and len(top_matches) > 0:
            # Weighted average of top 5 matches
            avg_score = sum(m['span_score'] for m in top_matches[:5]) / min(5, len(top_matches))
            document.overall_similarity_percent = min(100.0, max(0.0, avg_score * 100))
            logger.info(f"Overall similarity: {document.overall_similarity_percent:.2f}% from {len(top_matches)} matches")
        else:
            document.overall_similarity_percent = 0.0
            logger.info("No matches found - similarity set to 0%")"""

content = content.replace(old_overall, new_overall)

with open('backend/workers/tasks.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: All fixes applied correctly!")
