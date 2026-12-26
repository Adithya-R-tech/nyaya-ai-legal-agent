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


def research_applicable_laws(
    extracted_text: str,
    case_analysis: str = "",
    law_framework: str = "Both (Mapping View)",
    court_level: str = "Madras High Court / Madurai Bench",
    client_side: str = "Accused / Defense",
) -> str:
    """
    Maps applicable BNS/BNSS/BSA and IPC/CrPC/IEA sections based on case facts
    and provides structured legal principles, supporting vs. opposing arguments,
    and research verification pointers (Indian Kanoon / e-SCR queries).
    """
    client = _get_gemini_client()

    prompt = f"""
You are an expert Indian Legal Researcher specializing in Criminal, Civil, and Property Law for Tamil Nadu courts ({court_level}).

Selected Law Framework: {law_framework}
Representing Side: {client_side}

Case Record & Analysis:
---
{extracted_text}

{case_analysis}
---

Provide a courtroom-ready Legal Research Brief with these EXACT 4 sections:

## 1. Applicable Statutory Sections ({law_framework})
Create a clean Markdown table mapping every relevant offence, procedure, or civil/property provision:
| Old Law (IPC / CrPC / IEA) | New Law (BNS / BNSS / BSA) | Provision Title | Why It Applies to These Facts |
*(If the case is purely civil/property, include relevant CPC, Transfer of Property Act, Registration Act, or Tamil Nadu Patta Passbook Act sections.)*

## 2. Core Legal Principles & Precedent Directions
- Outline **for-the-case** principles supporting **{client_side}**.
- Outline **against-the-case** principles the opposing counsel may raise, along with how to counter them.

## 3. Verified Case Law Research Queries (Anti-Hallucination Safe)
**CRITICAL RULE:** Do NOT invent, guess, or fabricate case names, citations, or judgment years.
Instead, provide 4–6 exact copy-paste search queries tailored for **Indian Kanoon (`indiankanoon.org`)**, **Supreme Court e-SCR**, and **Madras High Court** portals to locate the latest binding precedents on these exact facts.

## 4. Recommended Next Legal Steps / Drafts
Suggest 3–5 concrete next actions for the advocate (e.g., Bail/Anticipatory Bail grounds, Quash Petition under Sec. 528 BNSS / 482 CrPC, Written Statement points, or key missing documents to summon).
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text