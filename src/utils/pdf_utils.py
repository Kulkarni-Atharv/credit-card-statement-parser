from typing import Optional, List
import os
import io
import tempfile
import platform
import PyPDF2
import pdfplumber
import warnings

# Optional imports for OCR support
try:
    import pytesseract
    import pdf2image
    HAS_OCR_SUPPORT = True
except ImportError:
    HAS_OCR_SUPPORT = False

# Suppress warnings
warnings.filterwarnings('ignore')

class PDFUtils:
    """Utility class for handling PDF files and text extraction with multiple fallback methods."""

    @staticmethod
    def extract_text_from_pdf(pdf_path: str, use_ocr: bool = True) -> str:
        """
        Extract text from a PDF file using multiple methods.
        
        Args:
            pdf_path (str): Path to the PDF file
            use_ocr (bool): Whether to attempt OCR if other methods fail
            
        Returns:
            str: Extracted text content
            
        Raises:
            ValueError: If text cannot be extracted using any method
        """
        # First check if file exists
        if not os.path.exists(pdf_path):
            raise ValueError(f"PDF file not found: {pdf_path}")
            
        # Check if file is readable
        try:
            with open(pdf_path, 'rb') as f:
                first_bytes = f.read(4)
                if first_bytes != b'%PDF':
                    raise ValueError(f"File does not appear to be a valid PDF: {pdf_path}")
        except Exception as e:
            raise ValueError(f"Could not read file {pdf_path}: {str(e)}")

        methods = [
            PDFUtils._extract_text_pdfplumber,
            PDFUtils._extract_text_pypdf2,
        ]
        
        # Add OCR method if available and enabled
        if use_ocr and HAS_OCR_SUPPORT:
            methods.append(PDFUtils._extract_text_ocr)
        
        errors = []
        for method in methods:
            try:
                print(f"\nTrying {method.__name__}...")
                text = method(pdf_path)
                if text and len(text.strip()) > 0:
                    print(f"✓ Successfully extracted text using {method.__name__}")
                    return text
                else:
                    print(f"✗ {method.__name__} extracted no text")
            except Exception as e:
                error_msg = str(e)
                errors.append(f"{method.__name__}: {error_msg}")
                print(f"✗ {method.__name__} failed: {error_msg}")
        
        # If we get here, all methods failed
        error_msg = "\nFailed to extract text using all available methods:\n"
        error_msg += "\n".join(f"• {err}" for err in errors)
        error_msg += "\n\nTroubleshooting steps:"
        error_msg += "\n1. Verify that the PDF is not password-protected"
        error_msg += "\n2. Check if the PDF contains actual text (not just scanned images)"
        error_msg += "\n3. Try installing OCR support for better handling of scanned documents:"
        error_msg += "\n   - pip install pytesseract pdf2image"
        error_msg += "\n   - Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki"
        error_msg += "\n4. If the problem persists, try opening and resaving the PDF in Adobe Acrobat"
        raise ValueError(error_msg)

    @staticmethod
    def _extract_text_pdfplumber(pdf_path: str) -> Optional[str]:
        """Extract text using pdfplumber (best for formatted PDFs)."""
        print("Attempting text extraction with pdfplumber...")
        with pdfplumber.open(pdf_path) as pdf:
            pages = []
            for page in pdf.pages:
                try:
                    text = page.extract_text()
                    if text:
                        pages.append(text)
                except Exception:
                    continue
            return "\n".join(pages) if pages else None

    @staticmethod
    def _extract_text_pypdf2(pdf_path: str) -> Optional[str]:
        """Extract text using PyPDF2 (good fallback for simple PDFs)."""
        print("Attempting text extraction with PyPDF2...")
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            pages = []
            for page in reader.pages:
                try:
                    text = page.extract_text()
                    if text:
                        pages.append(text)
                except Exception:
                    continue
            return "\n".join(pages) if pages else None

    @staticmethod
    def _extract_text_ocr(pdf_path: str) -> Optional[str]:
        """Extract text using OCR (requires additional dependencies)."""
        if not HAS_OCR_SUPPORT:
            return None
            
        print("Attempting text extraction with OCR...")
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                # Convert PDF to images
                images = pdf2image.convert_from_path(pdf_path)
                text_parts = []
                
                for i, image in enumerate(images):
                    # Extract text using OCR directly from PIL Image
                    text = pytesseract.image_to_string(image)
                    if text:
                        text_parts.append(text)
                
                return "\n".join(text_parts) if text_parts else None
        except Exception as e:
            print(f"OCR extraction failed: {str(e)}")
            return None

    @staticmethod
    def get_available_methods() -> List[str]:
        """Get list of available text extraction methods."""
        methods = ["pdfplumber", "PyPDF2"]
        if HAS_OCR_SUPPORT:
            methods.append("OCR (Tesseract)")
        return methods