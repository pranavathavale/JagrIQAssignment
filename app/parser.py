from datetime import date

import pdfplumber
import re
from typing import List, Dict

date_regex = r"(\b(?:\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b)"

def text_extraction_from_pdf(path: str):
    pages_text = []

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages_text.append(text)

    full_text = "\n".join(pages_text)
    return pages_text, full_text

def split_paragraphs_with_pages(pages_text: List[str]) -> List[Dict]:
    paragraphs = []
    para_id = 1

    for page_num, text in enumerate(pages_text, start=1):
        parts = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
        for part in parts:
            paragraphs.append({
                "id": f"p{para_id}",
                "page": page_num,
                "text": part
            })
            para_id += 1

    return paragraphs

def get_clean_lines(full_text: str):
    lines = []
    raw_lines = full_text.splitlines()
    for line in raw_lines:
        cleaned_line = line.strip()
        if cleaned_line:
            lines.append(cleaned_line)
    return lines

def extract_metadata(full_text: str) -> Dict:
    meta_data = {}

    lines = get_clean_lines(full_text)

    if lines:
        meta_data["title"] = lines[0]
    else:
        meta_data["title"] = "Unknown Title"


    court_name_search = re.search(r"(Supreme Court|High Court(?: of [A-Za-z ]+)?)",
        full_text,
        re.IGNORECASE
        )

    if court_name_search.group(0):
        meta_data["court"] = court_name_search.group(0)
    else:
        meta_data["court"] = "Unknown Court"

    date = re.search(date_regex, full_text)
    if date:
        meta_data["date"] = date.group(0)
    else:
        meta_data["date"] = None

    citations = re.findall(
        r"[A-Z][A-Za-z&\., ]+\s(?:v\.?|vs\.?|versus)\s[A-Z][A-Za-z&,\.\- ]+",
        full_text
    )
    meta_data["citations"] = list(dict.fromkeys(citations))

    return meta_data

def extract_sections(full_text: str) -> Dict:
    sections = {}
    patterns = {
        "facts": r"(Facts|Background|Facts of the Case)[:\n]",
        "issues": r"(Issues|Questions|Points for Consideration)[:\n]",
        "arguments": r"(Arguments|Submissions)[:\n]",
        "ratio": r"(Ratio|Ratio decidendi)[:\n]",
        "holding": r"(Holding|Decision|Order)[:\n]"
    }

    for section_name, pattern in patterns.items():
        section_match = re.search(pattern + r"(.+?)(?=\n[A-Z][a-z]+:|\Z)",
                                  full_text,
                                  re.IGNORECASE | re.DOTALL)
        if section_match:
            sections[section_name] = section_match.group(1)
        else:
            sections[section_name] = ""

    return sections

def extract_arguments(full_text: str) -> Dict:
    patterns = {
        "petitioner": r"(Petitioner(?:'s)? Arguments|Petitioner(?:'s)? Submissions|Arguments of the Petitioner)[:\n](.+?)(?=Respondent|Ratio|Holding|\Z)",
        "respondent": r"(Respondent(?:'s)? Arguments|Respondent(?:'s)? Submissions|Arguments of the Respondent)[:\n](.+?)(?=Ratio|Holding|\Z)"
    }

    result = {"petitioner": "", "respondent": ""}

    for key, pattern in patterns.items():
        arguments_match = re.search(pattern, full_text, re.IGNORECASE | re.DOTALL)
        if arguments_match:
            result[key] = arguments_match.group(2).strip()

    return result


def extract_tables_from_pdf(path: str) -> List[Dict]:
    tables_output = []

    with pdfplumber.open(path) as pdf:
        table_id = 1

        for page_num, page in enumerate(pdf.pages, start=1):
            try:
                tables = page.extract_tables()
                for table in tables:
                    tables_output.append({
                        "table_id": table_id,
                        "page": page_num,
                        "rows": table
                    })
                    table_id += 1
            except:
                continue

    return tables_output

def extract_citations_with_locations(pages_text, paragraphs, case_title):
    citation_pattern = r"[A-Z][A-Za-z&\., ]+\s(?:v\.?|vs\.?|versus)\s[A-Z][A-Za-z&,\.\- ]+"
    citations = {}

    self_norm = normalize_citation(case_title)
    # PAGE DETECTION
    for page_num, text in enumerate(pages_text, start=1):
        matches = re.findall(citation_pattern, text)
        for c in matches:
            norm = normalize_citation(c)
            if norm == self_norm:
                continue
            if norm not in citations:
                citations[norm] = {"citation": c, "pages": set(), "paragraphs": set()}
            citations[norm]["pages"].add(page_num)

    # PARAGRAPH DETECTION
    for para in paragraphs:
        matches = re.findall(citation_pattern, para["text"])
        for c in matches:
            norm = normalize_citation(c)
            if norm == self_norm:
                continue
            if norm in citations:
                citations[norm]["paragraphs"].add(para["id"])
            else:
                # paragraph shows a citation not detected in page-level
                citations[norm] = {"citation": c, "pages": set(), "paragraphs": {para["id"]}}

    # Convert sets → lists
    final_output = []
    for c, loc in citations.items():
        final_output.append({
            "citation": c,
            "pages": sorted(list(loc["pages"])),
            "paragraphs": sorted(list(loc["paragraphs"]))
        })

    return final_output

def normalize_citation(c: str) -> str:
    c = c.strip()
    c = re.sub(r"\son\b.*", "", c)  # remove trailing "on ..." patterns
    c = re.sub(r"[^\w\s\.]", "", c)  # remove odd punctuation
    c = re.sub(r"\s+", " ", c)  # collapse spaces
    return c.lower().strip()

def parse_pdf_to_json(path: str) -> Dict:
    pages_text, full_text = text_extraction_from_pdf(path)
    meta_data = extract_metadata(full_text)
    sections = extract_sections(full_text)
    arguments = extract_arguments(full_text)
    paragraphs = split_paragraphs_with_pages(pages_text)
    tables = extract_tables_from_pdf(path)
    citations = extract_citations_with_locations(pages_text, paragraphs, meta_data.get("title", "").lower())
    return {
        "title": meta_data.get("title"),
        "court": meta_data.get("court"),
        "date": meta_data.get("date"),
        "facts": sections.get("facts"),
        "issues": [s.strip() for s in sections.get("issues").splitlines() if s.strip()]
                   if sections.get("issues") else [],
        "arguments": arguments,
        "ratio": sections.get("ratio"),
        "holding": sections.get("holding"),
        "citations": citations,
        "paragraphs": paragraphs,
        "tables": tables
    }