import fitz  # PyMuPDF
from pdfminer.high_level import extract_text as pdfminer_extract
from docx import Document as DocxDocument
import pytesseract
from PIL import Image
import io
from typing import Tuple, Optional
import re


class DocumentExtractor:
    """Extract text from various document formats"""
    
    @staticmethod
    def extract_pdf(file_data: bytes) -> Tuple[str, dict]:
        """
        Extract text from PDF using PyMuPDF, fallback to OCR if needed.
        Returns (text_content, metadata)
        """
        metadata = {
            "method": "unknown",
            "page_count": 0,
            "ocr_used": False
        }
        
        try:
            # First try: PyMuPDF (fast, works for text PDFs)
            pdf_document = fitz.open(stream=file_data, filetype="pdf")
            metadata["page_count"] = pdf_document.page_count
            
            text_content = ""
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text_content += page.get_text()
            
            pdf_document.close()
            
            # If extracted text is too short, likely an image PDF - use OCR
            if len(text_content.strip()) < 100:
                metadata["method"] = "ocr"
                metadata["ocr_used"] = True
                text_content = DocumentExtractor._ocr_pdf(file_data, pdf_document.page_count)
            else:
                metadata["method"] = "pymupdf"
            
            return text_content, metadata
            
        except Exception as e:
            # Fallback: Try pdfminer
            try:
                text_content = pdfminer_extract(io.BytesIO(file_data))
                metadata["method"] = "pdfminer"
                return text_content, metadata
            except Exception as e2:
                raise Exception(f"Failed to extract PDF: PyMuPDF: {e}, pdfminer: {e2}")
    
    @staticmethod
    def _ocr_pdf(file_data: bytes, page_count: int) -> str:
        """Perform OCR on PDF pages"""
        pdf_document = fitz.open(stream=file_data, filetype="pdf")
        text_content = ""
        
        for page_num in range(page_count):
            page = pdf_document[page_num]
            # Render page to image
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Perform OCR
            page_text = pytesseract.image_to_string(img)
            text_content += page_text + "\n\n"
        
        pdf_document.close()
        return text_content
    
    @staticmethod
    def extract_docx(file_data: bytes) -> Tuple[str, dict]:
        """
        Extract text from DOCX file.
        Returns (text_content, metadata)
        """
        metadata = {"method": "python-docx"}
        
        try:
            document = DocxDocument(io.BytesIO(file_data))
            
            # Extract paragraphs
            text_content = "\n\n".join([para.text for para in document.paragraphs if para.text.strip()])
            
            # Extract core properties if available
            core_props = document.core_properties
            if core_props:
                metadata.update({
                    "title": core_props.title or "",
                    "author": core_props.author or "",
                    "created": str(core_props.created) if core_props.created else ""
                })
            
            return text_content, metadata
            
        except Exception as e:
            raise Exception(f"Failed to extract DOCX: {e}")
    
    @staticmethod
    def extract_text(file_data: bytes) -> Tuple[str, dict]:
        """
        Extract text from plain text file.
        Returns (text_content, metadata)
        """
        metadata = {"method": "text"}
        
        try:
            # Try UTF-8 first
            text_content = file_data.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback to latin-1
            try:
                text_content = file_data.decode('latin-1')
                metadata["encoding"] = "latin-1"
            except Exception as e:
                raise Exception(f"Failed to decode text file: {e}")
        
        return text_content, metadata
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalize text: whitespace, unicode, etc."""
        import unicodedata
        
        # Unicode normalization (NFKC)
        text = unicodedata.normalize('NFKC', text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove zero-width characters
        text = re.sub(r'[\u200b-\u200d\ufeff]', '', text)
        
        return text.strip()
    
    @staticmethod
    def extract_metadata(text: str) -> dict:
        """Extract metadata from text content (title, authors, etc.)"""
        metadata = {}
        
        # Simple heuristics for title (first non-empty line)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines:
            metadata["inferred_title"] = lines[0][:200]  # First line, max 200 chars
        
        # Try to detect author patterns (e.g., "Author: John Doe" or "By John Doe")
        author_patterns = [
            r'Author[s]?:\s*(.+)',
            r'By:\s*(.+)',
            r'Written by\s*(.+)'
        ]
        
        for pattern in author_patterns:
            match = re.search(pattern, text[:2000], re.IGNORECASE)
            if match:
                metadata["inferred_authors"] = match.group(1).strip()
                break
        
        return metadata
