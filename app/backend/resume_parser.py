import fitz
import re
from collections import Counter


def extract_text_from_pdf(pdf_file):
    """Extract text from PDF file with improved error handling."""
    text = ""
    try:
        content = pdf_file.read()
        if not content.startswith(b"%PDF"):
            return {"error": "Uploaded file is not a valid PDF."}

        doc = fitz.open(stream=content, filetype="pdf")
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
        return text

    except Exception as e:
        return {"error": f"PDF parsing error: {str(e)}"}


def clean_text(text):
    """Clean text while preserving important information."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _clean_name_candidate(candidate):
    candidate = re.sub(r"^[*_\-\s]+|[*_\-\s]+$", "", candidate)
    candidate = re.sub(r"[^\w\s'-]", " ", candidate)
    return re.sub(r"\s+", " ", candidate).strip()


def _is_valid_name_candidate(candidate):
    if not candidate or candidate.lower() == "not found":
        return False

    words = candidate.split()
    if not 1 <= len(words) <= 4:
        return False

    if any(len(word) < 2 for word in words):
        return False

    if re.search(r"[@:/\\\d]", candidate):
        return False

    return all(all(char.isalpha() or char in "-'" for char in word) for word in words)


def extract_name(text):
    """Extract candidate name from the resume header with stricter validation."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    skip_keywords = [
        "email", "phone", "linkedin", "github", "location", "address",
        "summary", "objective", "experience", "education", "skills",
        "project", "certification", "language", "contact", "resume", "title",
        "job", "position", "designation", "professional", "online", "mobile",
        "website", "portfolio", "github.com", "linkedin.com", "curriculum",
        "vitae", "profile", "developer", "engineer", "manager", "intern"
    ]

    labeled_patterns = [
        r"\b(?:full\s+name|candidate\s+name|name)\s*[:=]\s*([^\n|,]+)",
    ]

    for line in lines[:25]:
        for pattern in labeled_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                candidate = _clean_name_candidate(match.group(1))
                if _is_valid_name_candidate(candidate):
                    return candidate

    for line in lines[:15]:
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in skip_keywords):
            continue
        if re.search(r"[@:/\\]|\d", line):
            continue
        if len(line) > 60:
            continue

        candidate = _clean_name_candidate(line)
        if _is_valid_name_candidate(candidate):
            return candidate

    return "Not Found"


def extract_email(text):
    """Extract email address (handles multiple formats)."""
    patterns = [
        r"email\s*[:=]\s*([\w\.-]+@[\w\.-]+\.\w+)",
        r"(?:email|mail|contact)?\s*(?:[:=])?\s*([\w\.-]+@[\w\.-]+\.\w+)",
        r"([\w\.-]+@[\w\.-]+\.\w+)",  # Standard email format
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            email = match.group(1)
            # Validate email format
            if email.count("@") == 1 and "." in email:
                return email
    
    return "Not Found"


def extract_phone(text):
    """Extract phone number (supports multiple formats)."""
    patterns = [
        (r"phone\s*[:=]\s*([\d\s\-\+\(\)]+)", "labeled"),
        (r"contact\s*[:=]\s*([\d\s\-\+\(\)]+)", "labeled"),
        (r"(\+91[- ]?[6-9]\d{9})", "india"),  # India format +91XXXXXXXXXX
        (r"([6-9]\d{9})", "india"),  # India format XXXXXXXXXX
        (r"\+?\d{1,3}[- ]?\d{3}[- ]?\d{3}[- ]?\d{4}", "international"),  # +1-XXX-XXX-XXXX
        (r"\(\d{3}\)\s?\d{3}[- ]?\d{4}", "us"),  # (XXX) XXX-XXXX
    ]
    
    for pattern, ptype in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            phone = match.group(1) if match.groups() else match.group(0)
            # Clean up and validate
            phone = phone.strip()
            if len(re.sub(r"\D", "", phone)) >= 10:  # At least 10 digits
                return phone
    
    return "Not Found"


def extract_linkedin(text):
    """Extract LinkedIn profile URL."""
    match = re.search(r"(https?://)?(www\.)?linkedin\.com/in/[^\s]+", text, re.IGNORECASE)
    return match.group(0) if match else "Not Found"


def extract_github(text):
    """Extract GitHub profile URL."""
    match = re.search(r"(https?://)?(www\.)?github\.com/[^\s]+", text, re.IGNORECASE)
    return match.group(0) if match else "Not Found"


def extract_job_title(text):
    """Extract current/latest job title from various resume formats."""
    job_title_patterns = [
        r"job title\s*[:=]\s*([^\n]+)",
        r"designation\s*[:=]\s*([^\n]+)",
        r"position\s*[:=]\s*([^\n]+)",
        r"current\s+(?:role|position|title|designation)\s*[:=]\s*([^\n]+)",
        r"current\s+(?:role|position|title|designation)\s*[:=]?\s*([^\n]+)",
        # Common job titles
        r"\b(senior\s+)?(?:software\s+)?engineer(?:ing)?\b",
        r"\b(senior\s+)?(?:data\s+)?scientist\b",
        r"\b(?:full\s+)?stack\s+developer\b",
        r"\b(?:frontend|backend|mobile)\s+developer\b",
        r"\b(?:devops|cloud|solutions)\s+engineer\b",
        r"\bproduct\s+manager\b",
        r"\bproject\s+manager\b",
        r"\b(?:senior\s+)?analyst\b",
        r"\bmanager\b",
    ]
    
    text_lower = text.lower()
    
    # First try explicit patterns
    for pattern in job_title_patterns[:4]:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            title = match.group(1).strip() if match.groups() else match.group(0).strip()
            if len(title) > 3 and not any(k in title.lower() for k in ["summary", "objective", "experience"]):
                return title
    
    # Then try job title keyword patterns (prefer longer matches)
    matches = []
    for pattern in job_title_patterns[4:]:
        for match in re.finditer(pattern, text_lower):
            matches.append((match.group(0), match.start()))
    
    if matches:
        # Return the longest match (most specific job title)
        return sorted(matches, key=lambda x: len(x[0]), reverse=True)[0][0].title()
    
    return "Not Found"


def extract_education(text):
    """Extract education details with institutions and degrees."""
    education_keywords = [
        r"b\.tech|btech|bachelor of technology",
        r"b\.e|be|bachelor of engineering",
        r"b\.sc|bsc|bachelor of science",
        r"m\.tech|mtech|master of technology",
        r"m\.sc|msc|master of science",
        r"mba|master of business administration",
        r"bca|bachelor of computer applications",
        r"mca|master of computer applications",
        r"diploma",
        r"pg diploma"
    ]
    
    education = []
    lines = text.split("\n")
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        if any(re.search(pattern, line_lower) for pattern in education_keywords):
            education.append(line.strip())
            # Also capture next line if it contains institution/year
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line and len(next_line) > 5:
                    education.append(next_line)
    
    return list(dict.fromkeys(education))[:20]  # Remove duplicates, limit to 20


def extract_years_of_experience(text):
    """Extract years of experience with improved pattern matching."""
    patterns = [
        r"(\d+)\s*(?:\+)?\s*years?\s+(?:of\s+)?(?:professional\s+)?experience",
        r"experience\s*[:=]\s*(\d+)\s*(?:\+)?\s*years?",
        r"total experience\s*(?:[:=]\s*)?(\d+)\s*(?:\+)?\s*years?",
        r"(?:working\s+)?(?:experience|work\s+experience)\s*(?::|=)?\s*(\d+)\s*(?:\+)?\s*years?",
        r"currently\s+(?:working\s+)?(?:with\s+)?(\d+)\s*(?:\+)?\s*years?",
        r"over\s+(\d+)\s*years?\s+(?:of\s+)?experience",
    ]
    
    years_found = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            years_found.extend([int(m) for m in matches if m.isdigit()])
    
    # Return the maximum found (usually most accurate)
    if years_found:
        return max(years_found)
    
    return 0


def extract_projects(text):
    """Extract project details with better filtering."""
    project_keywords = [
        r"project\s*[:=]?",
        r"projects\s*[:=]?",
        r"key projects?",
        r"developed.*?(?:project|application|system)",
        r"built.*?(?:project|application|system|tool)",
        r"created.*?(?:project|application|system)"
    ]
    
    projects = []
    lines = text.split("\n")
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        if any(re.search(pattern, line_lower) for pattern in project_keywords):
            if len(line.strip()) > 10:
                projects.append(line.strip())
    
    return list(dict.fromkeys(projects))[:20]  # Remove duplicates, limit to 20


def extract_experience(text):
    """Extract work experience details."""
    experience_keywords = [
        r"work experience",
        r"professional experience",
        r"employment",
        r"worked at",
        r"worked as",
        r"intern at|internship at",
        r"employed as"
    ]
    
    experience = []
    lines = text.split("\n")
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        if any(re.search(pattern, line_lower) for pattern in experience_keywords):
            if len(line.strip()) > 10:
                experience.append(line.strip())
    
    return list(dict.fromkeys(experience))[:25]  # Remove duplicates, limit to 25


def extract_certifications(text):
    """Extract certifications and courses."""
    certification_keywords = [
        r"certification\s*(?:[:=])?",
        r"certified\s+(?:in)?",
        r"certifications?",
        r"course\s*(?:[:=])?",
        r"training\s+(?:in)?",
        r"credential",
        r"license"
    ]
    
    certifications = []
    lines = text.split("\n")
    
    for line in lines:
        line_lower = line.lower()
        if any(re.search(pattern, line_lower) for pattern in certification_keywords):
            if len(line.strip()) > 8:
                certifications.append(line.strip())
    
    return list(dict.fromkeys(certifications))[:20]  # Remove duplicates, limit to 20


def extract_languages(text):
    """Extract languages known."""
    language_keywords = [
        r"languages?\s*(?:[:=])?",
        r"languages?\s+(?:known|spoken)",
        r"language proficiency"
    ]
    
    languages = []
    common_languages = [
        "english", "hindi", "spanish", "french", "german", 
        "chinese", "japanese", "korean", "arabic", "portuguese",
        "russian", "italian", "dutch", "swedish", "polish",
        "tamil", "telugu", "kannada", "malayalam", "marathi", "gujarati"
    ]
    
    text_lower = text.lower()
    
    # Look for language section
    for pattern in language_keywords:
        if re.search(pattern, text_lower):
            # Extract languages mentioned after the keyword
            match = re.search(pattern + r"([^\n]+)", text_lower)
            if match:
                lang_text = match.group(1)
                for lang in common_languages:
                    if lang in lang_text:
                        languages.append(lang.title())
    
    # Also search for common language mentions
    for lang in common_languages:
        if re.search(r"\b" + lang + r"\b", text_lower):
            languages.append(lang.title())
    
    return list(dict.fromkeys(languages))  # Remove duplicates


def extract_summary_or_objective(text):
    """Extract professional summary or objective with improved parsing."""
    summary_patterns = [
        # Pattern 1: Section header with colon
        r"(?:professional\s+)?summary\s*[:=]\s*([^\n]+(?:\n(?!experience|education|project|skill|certification|language)[^\n]+)*)",
        r"objective\s*[:=]\s*([^\n]+(?:\n(?!experience|education|project|skill|certification|language)[^\n]+)*)",
        r"professional\s+(?:profile|overview)\s*[:=]?\s*([^\n]+(?:\n(?!experience|education|project|skill|certification|language)[^\n]+)*)",
        # Pattern 2: Just the text after header
        r"(?:professional\s+)?summary\s*\n+([^\n]+(?:\n(?!experience|education|project)[^\n]+)*)",
        r"objective\s*\n+([^\n]+(?:\n(?!experience|education|project)[^\n]+)*)",
    ]
    
    for pattern in summary_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            summary = match.group(1).strip()
            if len(summary) > 20:  # Ensure minimum meaningful content
                # Limit to first 500 chars but try to end at sentence boundary
                if len(summary) > 500:
                    summary = summary[:500].rsplit('.', 1)[0] + '.'
                return summary
    
    return "Not Found"


def parse_resume(pdf_file):
    """Parse complete resume and extract all profile details."""
    raw_text = extract_text_from_pdf(pdf_file)

    if isinstance(raw_text, dict) and "error" in raw_text:
        return raw_text

    cleaned_text = clean_text(raw_text)

    return {
        "raw_text": raw_text,
        "cleaned_text": cleaned_text,
        "word_count": len(cleaned_text.split()),
        
        # Personal Information
        "name": extract_name(raw_text),
        "email": extract_email(raw_text),
        "phone": extract_phone(raw_text),
        "linkedin": extract_linkedin(raw_text),
        "github": extract_github(raw_text),
        
        # Professional Information
        "job_title": extract_job_title(raw_text),
        "summary": extract_summary_or_objective(raw_text),
        "years_of_experience": extract_years_of_experience(raw_text),
        
        # Education & Skills
        "education": extract_education(raw_text),
        "certifications": extract_certifications(raw_text),
        "languages": extract_languages(raw_text),
        
        # Experience & Projects
        "experience": extract_experience(raw_text),
        "projects": extract_projects(raw_text),
    }
