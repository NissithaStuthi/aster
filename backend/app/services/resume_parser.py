from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Any

import docx
import pymupdf
from fastapi import HTTPException, status

PROGRAMMING_LANGUAGES = [
    ("Python", r"\bpython\b"),
    ("Java", r"\bjava\b"),
    ("JavaScript", r"\bjavascript\b"),
    ("TypeScript", r"\btypescript\b"),
    ("C++", r"(?<![a-zA-Z0-9])c\+\+(?![a-zA-Z0-9])"),
    ("C#", r"(?<![a-zA-Z0-9])c#(?![a-zA-Z0-9])"),
    ("Go", r"\bgolang\b|\bgo\b"),
    ("SQL", r"\bsql\b"),
    ("HTML", r"\bhtml5?\b"),
    ("CSS", r"\bcss3?\b"),
]

FRAMEWORKS_AND_TOOLS = [
    ("React", r"\breact(?:\.js|js)?\b"),
    ("Spring Boot", r"\bspring\s*boot\b"),
    ("FastAPI", r"\bfastapi\b"),
    ("Django", r"\bdjango\b"),
    ("Node.js", r"\bnode(?:\.js|js)?\b"),
    ("PostgreSQL", r"\bpostgres(?:ql)?\b"),
    ("MySQL", r"\bmysql\b"),
    ("MongoDB", r"\bmongodb\b"),
    ("Redis", r"\bredis\b"),
    ("Docker", r"\bdocker\b"),
    ("Kubernetes", r"\bkubernetes\b|\bk8s\b"),
    ("Git", r"\bgit\b"),
    ("AWS", r"\baws\b|amazon web services"),
    ("Tailwind CSS", r"\btailwind(?:\s*css)?\b"),
    ("SQLAlchemy", r"\bsqlalchemy\b"),
    ("REST APIs", r"\brest(?:ful)?\s*apis?\b"),
    ("Microservices", r"\bmicroservices?\b"),
    ("CI/CD", r"\bci/cd\b"),
    ("Linux", r"\blinux\b"),
    ("PyMuPDF", r"\bpymupdf\b"),
    ("Scikit-Learn", r"\bscikit-learn\b|\bsklearn\b"),
]

CORE_CONCEPTS = [
    ("Data Structures", r"\bdata\s+structures?\b|\bdsa\b"),
    ("Algorithms", r"\balgorithms?\b"),
    ("System Design", r"\bsystem\s+design\b"),
    ("Machine Learning", r"\bmachine\s+learning\b"),
    ("NLP", r"\bnlp\b|natural\s+language\s+processing"),
    ("Object-Oriented Programming", r"\boops?\b|object[- ]oriented"),
    ("Database Management", r"\bdbms\b|database\s+management"),
]

SECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("education", re.compile(r"^(?:education|academic\s+background|qualifications?)\b", re.I)),
    ("skills", re.compile(r"^(?:technical\s+skills|skills|core\s+competencies|tech\s+stack)\b", re.I)),
    (
        "experience",
        re.compile(
            r"^(?:work\s+experience|professional\s+experience|experience|employment|internships?)\b",
            re.I,
        ),
    ),
    ("projects", re.compile(r"^(?:projects?|academic\s+projects?|key\s+projects?)\b", re.I)),
    ("certifications", re.compile(r"^(?:certifications?|licenses?\s*&?\s*certifications?|courses)\b", re.I)),
    ("summary", re.compile(r"^(?:summary|profile|objective|about)\b", re.I)),
]


def validate_resume_upload(filename: str | None, content: bytes, max_bytes: int) -> tuple[str, str]:
    """Validate extension, size, and magic bytes for PDF/DOCX uploads."""
    clean_name = Path(filename or "resume").name
    ext = Path(clean_name).suffix.lower().lstrip(".")
    if ext not in {"pdf", "docx"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF (.pdf) and Word (.docx) resumes are supported.",
        )
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded resume file is empty.",
        )
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Resume file exceeds the maximum allowed size.",
        )
    if ext == "pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File content does not match a valid PDF document.",
        )
    if ext == "docx" and not content.startswith(b"PK"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File content does not match a valid DOCX document.",
        )
    return clean_name, ext


def extract_text_from_bytes(content: bytes, file_type: str) -> str:
    """Extract raw text from PDF (PyMuPDF) or DOCX (python-docx) bytes."""
    if file_type == "pdf":
        try:
            with pymupdf.open(stream=content, filetype="pdf") as doc:
                pages = [page.get_text("text").strip() for page in doc]
                return "\n".join(p for p in pages if p)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to parse the uploaded PDF file.",
            ) from exc

    if file_type == "docx":
        try:
            document = docx.Document(io.BytesIO(content))
            chunks: list[str] = [p.text.strip() for p in document.paragraphs if p.text.strip()]
            for table in document.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        chunks.append(row_text)
            return "\n".join(chunks)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to parse the uploaded DOCX file.",
            ) from exc

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type.")


def _split_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"header": []}
    current = "header"
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        cleaned_heading = re.sub(r"[:\-–—]+$", "", line).strip()
        matched_section = None
        if len(cleaned_heading) <= 45:
            for name, pattern in SECTION_PATTERNS:
                if pattern.match(cleaned_heading):
                    matched_section = name
                    break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return sections


def _match_catalog(text: str, catalog: list[tuple[str, str]]) -> list[str]:
    found: list[str] = []
    for label, pattern in catalog:
        if re.search(pattern, text, re.IGNORECASE):
            found.append(label)
    return found


def _extract_education(lines: list[str], full_text: str) -> dict[str, Any]:
    block = "\n".join(lines) if lines else full_text

    degree_match = re.search(
        r"\b(B\.?Tech|B\.?E\.?|M\.?Tech|M\.?E\.?|MCA|BCA|B\.?Sc|M\.?Sc|Bachelor\s+of\s+[A-Za-z &]+|Master\s+of\s+[A-Za-z &]+)\b",
        block,
        re.IGNORECASE,
    )
    branch_match = re.search(
        r"\b(Computer\s+Science(?:\s*(?:&|and)\s*Engineering)?|Information\s+Technology|Electronics(?:\s*(?:&|and)\s*Communication)?|Data\s+Science|Artificial\s+Intelligence|Software\s+Engineering)\b",
        block,
        re.IGNORECASE,
    )
    cgpa_match = re.search(r"(?:CGPA|GPA)\s*[:\-]?\s*(\d{1,2}(?:\.\d{1,2})?)", block, re.IGNORECASE)
    year_matches = re.findall(r"\b(20[1-3]\d)\b", block)

    institution = None
    for line in lines:
        if re.search(r"\b(University|Institute|College|IIT|NIT|IIIT|School)\b", line, re.I):
            institution = line
            break

    cgpa_val: float | None = None
    if cgpa_match:
        parsed_cgpa = float(cgpa_match.group(1))
        if 0.0 <= parsed_cgpa <= 10.0:
            cgpa_val = parsed_cgpa

    return {
        "degree": degree_match.group(0) if degree_match else None,
        "branch": branch_match.group(0) if branch_match else None,
        "institution": institution,
        "graduation_year": int(year_matches[-1]) if year_matches else None,
        "cgpa": cgpa_val,
        "entries": lines[:5],
    }


def _clean_entries(lines: list[str], limit: int = 8) -> list[str]:
    cleaned: list[str] = []
    for line in lines:
        item = re.sub(r"^[•\-\*\u2022]+\s*", "", line).strip()
        if item:
            cleaned.append(item)
        if len(cleaned) >= limit:
            break
    return cleaned


def parse_resume_text(raw_text: str) -> dict[str, Any]:
    """Extract structured qualifications, skills, projects, experience, and certifications."""
    sections = _split_sections(raw_text)

    languages = _match_catalog(raw_text, PROGRAMMING_LANGUAGES)
    tools = _match_catalog(raw_text, FRAMEWORKS_AND_TOOLS)
    concepts = _match_catalog(raw_text, CORE_CONCEPTS)

    education = _extract_education(sections.get("education", []), raw_text)
    projects = _clean_entries(sections.get("projects", []))
    experience = _clean_entries(sections.get("experience", []))
    certifications = _clean_entries(sections.get("certifications", []))

    exp_joined = " ".join(experience)
    has_internship = bool(re.search(r"\bintern(?:ship)?\b", exp_joined, re.I))
    internship_company = None
    if has_internship:
        for line in experience:
            if re.search(r"\bintern(?:ship)?\b", line, re.I):
                internship_company = line
                break

    if not certifications:
        for line in raw_text.splitlines():
            if re.search(r"\b(certified|certification|nptel|aws certified|oracle)\b", line, re.I):
                certifications.append(line.strip())
                if len(certifications) >= 5:
                    break

    return {
        "education": education,
        "programming_languages": languages,
        "tools_and_frameworks": tools,
        "skills": concepts,
        "all_skills": list(dict.fromkeys([*languages, *tools, *concepts])),
        "projects": projects,
        "experience": experience,
        "has_internship": has_internship,
        "internship_company": internship_company,
        "certifications": certifications,
    }
