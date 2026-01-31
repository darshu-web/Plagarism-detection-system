# Installation Guide for Advanced Plagiarism Detection

## Quick Start

### 1. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Download spaCy Language Model

The knowledge graph feature requires the English language model:

```bash
python -m spacy download en_core_web_sm
```

### 3. Configure Semantic Model (Optional)

By default, the system uses `paraphrase-MiniLM-L6-v2` for best paraphrase detection.

To change the model, set the environment variable:

```bash
# Windows PowerShell
$env:SEMANTIC_MODEL = "paraphrase-mpnet"

# Linux/Mac
export SEMANTIC_MODEL="paraphrase-mpnet"
```

**Available Models:**
- `paraphrase-mini` - Default, 80MB, best for English paraphrase detection
- `paraphrase-mpnet` - 420MB, higher quality
- `mpnet` - 420MB, general purpose
- `minilm-l6` - 80MB, balanced
- `minilm-l12` - 120MB, better quality

### 4. Verify Installation

Test that all components load correctly:

```bash
python -c "
from similarity.semantic_similarity import SemanticSimilarity
from similarity.citation_sequence import CitationSequenceMatcher
from similarity.knowledge_graph import KnowledgeGraphComparator
from retrieval.web_search import WebSearcher

print('✅ All components loaded successfully!')
"
```

## Key Dependencies

### Essential for Advanced Features

- **sentence-transformers** (2.3.1) - Paraphrase detection
- **spacy** (3.7.4) - NLP processing for knowledge graphs
- **textacy** (0.13.0) - SVO triple extraction
- **networkx** (3.2.1) - Graph algorithms
- **textstat** (0.7.3) - Stylometric analysis
- **duckduckgo-search** (4.1.0) - Web retrieval
- **torch** (>=2.0.0) - Deep learning backend

### Removed (Unnecessary)

- ❌ **pdfminer.six** - Caused Docker issues, pymupdf is sufficient
- ❌ **pytesseract** - OCR not needed for text-based plagiarism detection

## Configuration

Edit `config.py` or use environment variables:

```python
# Semantic Model Selection
SEMANTIC_MODEL = "paraphrase-mini"

# Feature Toggles
ENABLE_CITATION_DETECTION = True
ENABLE_KNOWLEDGE_GRAPH = True
ENABLE_ANOMALY_DETECTION = True

# Web Retrieval
MAX_WEB_SOURCES = 50
PRIORITIZE_WIKIPEDIA = True
```

## Troubleshooting

### spaCy Model Not Found

```bash
python -m spacy download en_core_web_sm
```

### Sentence Transformer Download Issues

The first run will download the selected model (~80-420MB). Ensure you have:
- Stable internet connection
- Sufficient disk space (500MB recommended)

### Torch/CUDA Issues

If you don't have NVIDIA GPU, the system will automatically use CPU:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

## Next Steps

See [implementation_summary.md](file:///C:/Users/nagaj/.gemini/antigravity/brain/f334b07b-b019-4c3f-921f-081dc93fe57b/implementation_summary.md) for usage examples and feature documentation.
