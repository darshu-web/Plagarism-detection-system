import os
import logging
from sentence_transformers import SentenceTransformer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def download_models():
    """
    Download and cache the required models during build time.
    """
    # Define models to download
    models_to_download = [
        'sentence-transformers/LaBSE',
        'en_core_web_sm' # Spacy model handled by pip, but good to note
    ]
    
    cache_folder = os.environ.get('SENTENCE_TRANSFORMERS_HOME', '/models')
    
    logger.info(f"Downloading models to {cache_folder}...")
    
    for model_name in models_to_download:
        if 'sentence-transformers' in model_name:
            logger.info(f"Downloading {model_name}...")
            try:
                SentenceTransformer(model_name, cache_folder=cache_folder)
                logger.info(f"Successfully downloaded {model_name}")
            except Exception as e:
                logger.error(f"Failed to download {model_name}: {e}")
                raise e

if __name__ == "__main__":
    download_models()
