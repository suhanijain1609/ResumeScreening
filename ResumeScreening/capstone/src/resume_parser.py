"""
Resume Parser Module
Handles parsing of resumes from PDF, DOCX, and TXT formats.
"""

import os
import re
from typing import Optional
from pathlib import Path

from PyPDF2 import PdfReader
from docx import Document


class ResumeParser:
    """Parse resumes from various file formats."""
    
    SUPPORTED_FORMATS = ['.pdf', '.docx', '.doc', '.txt']
    
    def __init__(self):
        self.parsed_resumes = []
    
    def parse_file(self, file_path: str) -> Optional[dict]:
        """Parse a single resume file and extract text content."""
        path = Path(file_path)
        
        if not path.exists():
            print(f"File not found: {file_path}")
            return None
        
        ext = path.suffix.lower()
        
        if ext not in self.SUPPORTED_FORMATS:
            print(f"Unsupported format: {ext}")
            return None
        
        try:
            if ext == '.pdf':
                text = self._parse_pdf(file_path)
            elif ext in ['.docx', '.doc']:
                text = self._parse_docx(file_path)
            elif ext == '.txt':
                text = self._parse_txt(file_path)
            else:
                return None
            
            candidate_id = self._extract_candidate_id(path.stem, text)
            
            return {
                "candidate_id": candidate_id,
                "filename": path.name,
                "file_path": str(path),
                "format": ext[1:],
                "raw_text": text,
                "text_length": len(text)
            }
            
        except Exception as e:
            print(f"Error parsing {file_path}: {str(e)}")
            return None
    
    def _parse_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        reader = PdfReader(file_path)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n".join(text_parts)
    
    def _parse_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = Document(file_path)
        text_parts = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)
        
        return "\n".join(text_parts)
    
    def _parse_txt(self, file_path: str) -> str:
        """Extract text from TXT file."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    def _extract_candidate_id(self, filename: str, text: str) -> str:
        """Extract candidate ID from filename or generate one."""
        match = re.search(r'CAND_(\d+)', filename, re.IGNORECASE)
        if match:
            return f"CAND_{match.group(1)}"
        
        match = re.search(r'CAND_(\d+)', text, re.IGNORECASE)
        if match:
            return f"CAND_{match.group(1)}"
        
        return filename.replace(' ', '_')[:20]
    
    def parse_directory(self, directory_path: str) -> list:
        """Parse all resume files in a directory."""
        path = Path(directory_path)
        
        if not path.exists():
            print(f"Directory not found: {directory_path}")
            return []
        
        parsed_resumes = []
        
        for file_path in path.iterdir():
            if file_path.suffix.lower() in self.SUPPORTED_FORMATS:
                result = self.parse_file(str(file_path))
                if result:
                    parsed_resumes.append(result)
        
        parsed_resumes.sort(key=lambda x: x["candidate_id"])
        self.parsed_resumes = parsed_resumes
        
        print(f"Successfully parsed {len(parsed_resumes)} resumes")
        return parsed_resumes
    
    def get_statistics(self) -> dict:
        """Get statistics about parsed resumes."""
        if not self.parsed_resumes:
            return {}
        
        formats = {}
        total_length = 0
        
        for resume in self.parsed_resumes:
            fmt = resume["format"]
            formats[fmt] = formats.get(fmt, 0) + 1
            total_length += resume["text_length"]
        
        return {
            "total_resumes": len(self.parsed_resumes),
            "formats": formats,
            "avg_text_length": total_length / len(self.parsed_resumes),
            "min_text_length": min(r["text_length"] for r in self.parsed_resumes),
            "max_text_length": max(r["text_length"] for r in self.parsed_resumes)
        }


def clean_text(text: str) -> str:
    """Clean and normalize resume text."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\.\,\-\@\+\(\)\/\:\;]', '', text)
    text = text.strip()
    return text


def extract_email(text: str) -> Optional[str]:
    """Extract email address from text."""
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract phone number from text."""
    patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
        r'\d{10}',
        r'\d{3}[-.\s]\d{3}[-.\s]\d{4}'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return None


def extract_linkedin(text: str) -> Optional[str]:
    """Extract LinkedIn URL from text."""
    pattern = r'linkedin\.com/in/[\w\-]+'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else None


if __name__ == "__main__":
    parser = ResumeParser()
    resumes_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "resumes")
    
    if os.path.exists(resumes_dir):
        results = parser.parse_directory(resumes_dir)
        stats = parser.get_statistics()
        print(f"\nStatistics: {stats}")
