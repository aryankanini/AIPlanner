"""Document Parser for PDF and DOCX files"""

import PyPDF2
import docx
from typing import Optional


def parse_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        from io import BytesIO
        pdf_file = BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    except Exception as e:
        return f"Error parsing PDF: {str(e)}"


def parse_docx(file_content: bytes) -> str:
    """Extract text from DOCX file"""
    try:
        from io import BytesIO
        doc_file = BytesIO(file_content)
        doc = docx.Document(doc_file)
        
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        return text.strip()
    except Exception as e:
        return f"Error parsing DOCX: {str(e)}"


def parse_document(filename: str, file_content: bytes) -> Optional[str]:
    """Parse document based on file extension"""
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return parse_pdf(file_content)
    elif filename_lower.endswith('.docx'):
        return parse_docx(file_content)
    elif filename_lower.endswith('.doc'):
        return parse_docx(file_content)  # Try docx parser for .doc
    elif filename_lower.endswith('.txt'):
        try:
            return file_content.decode('utf-8')
        except:
            return file_content.decode('latin-1')  # Fallback encoding
    else:
        return None
