import os
from google import genai
from dotenv import load_dotenv

load_dotenv()


def _get_gemini_client():
    """Returns an initialized Gemini API client using GEMINI_API_KEY."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")
    return genai.Client(api_key=api_key)


def analyze_case_file(
    extracted_text: str,
    case_title: str = "",
    client_side: str = "Accused / Defense",
    court_level: str = "District & Sessions Court (TN)",
) -> str:
    """
    Analyzes extracted/translated case documents to produce:
    1. Executive Case Summary
    2. Chronological Event Timeline (table)
    3. Contradictions & Discrepancies across documents
    4. Suggested Cross-Examination Questions tailored to the advocate's side
    """
    client = _get_gemini_client()

    prompt = f"""
You are a Senior Trial Advocate and Legal Strategist practicing in India (Tamil Nadu / Madras High Court & District Courts).

Case Title / Ref No.: {case_title or "Untitled Case"}
Representing Side: {client_side}
Court / Jurisdiction: {court_level}

Below is the extracted & translated text of all uploaded case documents:
---
{extracted_text}
---

Carefully analyze the entire record and produce a structured, courtroom-ready analysis with these EXACT 4 sections:

## 1. Executive Case Summary
- Concise 4–6 bullet summary of core facts, parties involved, alleged offence/dispute, and current procedural posture.

## 2. Chronological Event Timeline
Create a clean Markdown table with columns:
| Date & Time | Event Description | Source Document / Page | Significance |
*(Sort strictly in chronological order. Mark missing/unclear dates as `[Date Unclear]`.)*

## 3. Contradictions, Mismatches & Loopholes
List EVERY inconsistency found across documents or witness statements (dates, times, amounts, survey numbers, names, locations, sequence of events, missing signatures/stamps, or procedural delays).
Format each item as:
- **[High / Medium / Low Impact] Issue Title**
  - **Conflict:** Quote/compare the exact conflicting statements with source document/page.
  - **Legal Advantage for {client_side}:** Explain how the advocate can use this point in court.
*(If no clear contradiction exists in the uploaded text, state that explicitly and note what additional documents should be requested.)*

## 4. Suggested Cross-Examination Questions
Draft 6–10 sharp, leading, courtroom-ready cross-examination questions tailored specifically for **{client_side}** to expose contradictions, bias, delay, or lack of documentary proof. Group them by witness or issue where possible.

Important Rules:
- Rely ONLY on the provided document text. Do NOT fabricate facts, dates, or quotes.
- Do NOT confuse a Crime No., FIR No., or C.C. No. with statutory Sections (only list Sections if explicitly stated in the text).
- Keep the tone formal, sharp, and practical for an Indian trial advocate.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text