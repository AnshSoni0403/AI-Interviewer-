import io
import re
from PyPDF2 import PdfReader
from docx import Document

class ResumeParser:
    """Parse resume files and extract text content"""
    
    def extract_text(self, uploaded_file):
        """Extract text from PDF or DOCX file"""
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'pdf':
            return self._extract_from_pdf(uploaded_file)
        elif file_extension in ['docx', 'doc']:
            return self._extract_from_docx(uploaded_file)
        else:
            raise ValueError("Unsupported file format")
    
    def _extract_from_pdf(self, file):
        """Extract text from PDF"""
        try:
            pdf_reader = PdfReader(io.BytesIO(file.read()))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    def _extract_from_docx(self, file):
        """Extract text from DOCX"""
        try:
            doc = Document(io.BytesIO(file.read()))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
    
    def clean_text(self, text):
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters
        text = re.sub(r'[^\w\s.,;:!?-]', '', text)
        return text.strip()
