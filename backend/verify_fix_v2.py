
import sys
import logging
from sqlalchemy import desc

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from models.database import SessionLocal, Document, Job
    from similarity.scorer import scorer
except ImportError as e:
    logger.error(f"Import failed: {e}")
    sys.exit(1)

def check_database():
    print('--- Database Check ---')
    try:
        db = SessionLocal()
        latest_doc = db.query(Document).order_by(desc(Document.created_at)).first()
        if latest_doc:
            print(f'Latest Document ID: {latest_doc.id}')
            # Using getattr to avoid errors if field names differ
            fname = getattr(latest_doc, 'original_filename', getattr(latest_doc, 'filename', 'Unknown'))
            print(f'Filename: {fname}')
            
            sim = latest_doc.overall_similarity_percent
            if sim is not None:
                print(f'Similarity: {sim}%')
            else:
                print('Similarity: None')
            print(f'Created At: {latest_doc.created_at}')
            
            # Check associated job
            job = db.query(Job).filter(Job.id == latest_doc.job_id).first()
            if job:
                print(f'Job Status: {job.status}')
                print(f'Job Step: {job.current_step}')
                print(f'Error: {job.error_message}')
        else:
            print('No documents found in DB.')
    except Exception as e:
        print(f"Database error: {e}")
    finally:
        if 'db' in locals():
            db.close()

def check_scorer():
    print('\n--- Scorer Logic Test ---')
    try:
        total_words = 100
        matches = [
            {'start_word_index': 10, 'end_word_index': 20},
            {'start_word_index': 15, 'end_word_index': 25}
        ]
        result = scorer.compute_similarity_index(matches, total_words)
        print(f"Input: 2 overlapping matches (10-20, 15-25) in 100 words")
        print(f"Result Score: {result['similarity_index']}%")
        print(f"Matched Words: {result['matched_words']}")
        print(f"Color: {result['report_color']}")

        if result['similarity_index'] == 15:
            print('✅ Scorer Logic verified: Overlap handled correctly.')
        else:
            print('❌ Scorer Logic failed!')
    except AttributeError:
        print("❌ Scorer Logic failed: Method not found (AttributeError)")
    except Exception as e:
        print(f"❌ Scorer Logic failed: {e}")

if __name__ == "__main__":
    check_database()
    check_scorer()
