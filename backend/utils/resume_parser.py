"""
Resume Parser Utility
Extracts text, skills, education, and experience from uploaded PDF resumes.
"""

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract raw text from a PDF file."""
    # TODO: Use PyMuPDF or pdfplumber
    raise NotImplementedError

def parse_skills(text: str) -> list:
    """Extract a list of skills from resume text."""
    # TODO: Implement skill extraction logic
    raise NotImplementedError

def parse_education(text: str) -> dict:
    """Extract education details from resume text."""
    # TODO: Implement
    raise NotImplementedError

def build_profile(text: str, user_inputs: dict) -> dict:
    """Combine resume data and user form inputs into a structured profile."""
    # TODO: Implement
    raise NotImplementedError
