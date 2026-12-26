import os
import streamlit as st
from dotenv import load_dotenv

from agent.intake_ocr import extract_and_translate_document
from agent.analyzer import analyze_case_file
from agent.law_research import research_applicable_laws
from agent.reporter import generate_case_brief_docx

load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="NyayaAI — Intelligent Legal Assistant for Advocates",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle Creative Government / Judicial Emblem Watermark (SVG Data URI)
JUDICIAL_WATERMARK_SVG = """
<svg xmlns='http://www.w3.org/2000/svg' width='600' height='600' viewBox='0 0 200 200' opacity='0.05'>
  <g fill='none' stroke='%23D4AF37' stroke-width='1.5'>
    <circle cx='100' cy='100' r='82'/>
    <circle cx='100' cy='100' r='74'/>
    <circle cx='100' cy='100' r='16'/>
    <line x1='100' y1='32' x2='100' y2='145' stroke-width='3'/>
    <path d='M75 145 L125 145 L132 155 L68 155 Z' fill='%23D4AF37' opacity='0.3'/>
    <line x1='45' y1='62' x2='155' y2='62' stroke-width='2.5'/>
    <circle cx='100' cy='62' r='4' fill='%23D4AF37'/>
    <line x1='45' y1='62' x2='30' y2='102'/>
    <line x1='45' y1='62' x2='60' y2='102'/>
    <path d='M25 102 Q45 120 65 102 Z' fill='%23D4AF37' opacity='0.2'/>
    <line x1='155' y1='62' x2='140' y2='102'/>
    <line x1='155' y1='62' x2='170' y2='102'/>
    <path d='M135 102 Q155 120 175 102 Z' fill='%23D4AF37' opacity='0.2'/>
    <path d='M35 120 Q20 70 60 30' stroke-dasharray='4,4'/>
    <path d='M165 120 Q180 70 140 30' stroke-dasharray='4,4'/>
  </g>
</svg>
""".replace("\n", "").replace(" ", "%20")

# Royal Judicial CSS Styling
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600;700&display=swap');

    .stApp {{
        background-color: #0B1528;
        background-image: 
            radial-gradient(circle at 80% 10%, rgba(212, 175, 55, 0.08), transparent 40%),
            radial-gradient(circle at 15% 85%, rgba(29, 78, 216, 0.12), transparent 45%),
            url("data:image/svg+xml,{JUDICIAL_WATERMARK_SVG}");
        background-repeat: no-repeat, no-repeat, no-repeat;
        background-position: top right, bottom left, center center;
        background-attachment: fixed;
        background-size: auto, auto, 520px;
        color: #F1F5F9;
        font-family: 'Inter', sans-serif;
    }}
    .judicial-header {{
        background: linear-gradient(135deg, rgba(15, 29, 54, 0.92), rgba(10, 20, 38, 0.95));
        border: 1px solid rgba(212, 175, 55, 0.45);
        border-top: 4px solid #D4AF37;
        border-radius: 14px;
        padding: 28px 36px;
        margin-bottom: 24px;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.45);
    }}
    .emblem-badge {{
        display: inline-block;
        background: rgba(212, 175, 55, 0.15);
        color: #F3D27A;
        border: 1px solid rgba(212, 175, 55, 0.45);
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 10px;
    }}
    .judicial-title {{
        font-family: 'Cinzel', serif;
        font-size: 2.3rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 8px 0;
        letter-spacing: 0.04em;
    }}
    .judicial-title span {{
        color: #D4AF37;
    }}
    .judicial-subtitle {{
        color: #CBD5E1;
        font-size: 0.98rem;
        max-width: 820px;
        line-height: 1.6;
        margin: 0;
    }}
    .pillar-card {{
        background: rgba(15, 29, 54, 0.78);
        border: 1px solid rgba(212, 175, 55, 0.25);
        border-radius: 12px;
        padding: 18px 20px;
        height: 100%;
    }}
    .pillar-num {{
        color: #D4AF37;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        margin-bottom: 4px;
    }}
    .pillar-title {{
        color: #F8FAFC;
        font-size: 1.02rem;
        font-weight: 700;
        margin-bottom: 6px;
    }}
    .pillar-desc {{
        color: #94A3B8;
        font-size: 0.88rem;
        line-height: 1.45;
    }}
    section[data-testid="stSidebar"] {{
        background-color: #08101E;
        border-right: 1px solid rgba(212, 175, 55, 0.25);
    }}
    div.stButton > button {{
        background: linear-gradient(90deg, #B8860B, #D4AF37);
        color: #0B1528;
        border: none;
        border-radius: 8px;
        padding: 0.65rem 1.4rem;
        font-weight: 700;
        font-size: 0.98rem;
        letter-spacing: 0.03em;
        width: 100%;
        box-shadow: 0 4px 18px rgba(212, 175, 55, 0.3);
        transition: all 0.2s ease;
    }}
    div.stButton > button:hover {{
        background: linear-gradient(90deg, #D4AF37, #F3D27A);
        color: #0B1528;
        transform: translateY(-1px);
    }}
    div[data-testid="stFileUploader"] {{
        background: rgba(15, 29, 54, 0.65);
        border: 1px dashed rgba(212, 175, 55, 0.55);
        border-radius: 12px;
        padding: 16px;
    }}
    button[data-baseweb="tab"] {{
        color: #CBD5E1 !important;
        font-weight: 600 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #D4AF37 !important;
        border-bottom-color: #D4AF37 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar Settings
with st.sidebar:
    st.markdown("### ⚖️ Case Settings")
    court_level = st.selectbox(
        "Jurisdiction / Court",
        [
            "Madras High Court / Madurai Bench",
            "District & Sessions Court (TN)",
            "Supreme Court of India",
            "Magistrate / Civil Court",
        ],
    )
    law_framework = st.radio(
        "Criminal Code Framework",
        ["New Codes (BNS / BNSS / BSA)", "Old Codes (IPC / CrPC / IEA)", "Both (Mapping View)"],
        index=2,
    )
    doc_language = st.selectbox(
        "Primary Document Language",
        ["Auto-Detect (Tamil + English)", "Tamil (Handwritten/Scanned)", "English"],
    )
    st.markdown("---")
    st.caption("🔒 **Confidentiality:** Documents are processed in-memory and never stored permanently.")

# Main Header
st.markdown(
    """
    <div class="judicial-header">
        <div class="emblem-badge">⚖️ LEGAL INTELLIGENCE SUITE • SATYAMEVA JAYATE</div>
        <h1 class="judicial-title">Nyaya<span>AI</span> — Advocate Case Co-Pilot</h1>
        <p class="judicial-subtitle">
            Upload Tamil handwritten documents, scanned FIRs, Patta/Chitta, Word drafts, or multi-page English case files. 
            NyayaAI extracts &amp; translates vernacular records, builds a chronological timeline, exposes witness contradictions, 
            maps BNS/IPC sections, and exports a court-ready Word Case Brief in minutes.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 3 Integrated Pillars
p1, p2, p3 = st.columns(3)
with p1:
    st.markdown(
        """
        <div class="pillar-card">
            <div class="pillar-num">MODULE 01 • VERNACULAR INTAKE</div>
            <div class="pillar-title">Tamil OCR → Legal English</div>
            <div class="pillar-desc">Reads scanned Tamil PDFs, Word (.docx) files, handwritten statements &amp; Patta/Chitta photos with accurate legal translation.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with p2:
    st.markdown(
        """
        <div class="pillar-card">
            <div class="pillar-num">MODULE 02 • CASE ANALYSIS</div>
            <div class="pillar-title">Timeline &amp; Contradictions</div>
            <div class="pillar-desc">Generates date-wise event tables, catches mismatches across documents &amp; drafts cross-exam questions.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with p3:
    st.markdown(
        """
        <div class="pillar-card">
            <div class="pillar-num">MODULE 03 • LAW RESEARCH</div>
            <div class="pillar-title">BNS / IPC &amp; Case Laws</div>
            <div class="pillar-desc">Maps applicable statutory sections and retrieves supporting vs. opposing judicial principles.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# Case Upload Section
st.markdown("### 📂 Upload Case Documents")
col_up, col_meta = st.columns([2.2, 1])

with col_up:
    uploaded_files = st.file_uploader(
        "Upload FIR, Charge Sheet, Witness Statements, Agreements, or Patta/Chitta (PDF, DOCX, PNG, JPG)",
        type=["pdf", "docx", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
    )

with col_meta:
    case_title = st.text_input("Case Title / Ref No.", placeholder="e.g., State vs. Ramesh (C.C. No. 142/2026)")
    client_side = st.selectbox("Representing", ["Accused / Defense", "Complainant / Petitioner", "Respondent / Defendant"])
    analyze_btn = st.button("⚖️ Analyze Case File")

# Processing & Live Output Tabs
if analyze_btn:
    if not uploaded_files:
        st.warning("Please upload at least one PDF, Word (.docx), or image document to analyze.")
    elif not os.getenv("GEMINI_API_KEY"):
        st.error("GEMINI_API_KEY missing in `.env` file. Please add your Gemini API key and restart.")
    else:
        try:
            with st.status("Analyzing case documents...", expanded=True) as status:
                st.write("🔍 **Module 01:** Extracting & translating Tamil/English documents...")
                intake_text = extract_and_translate_document(uploaded_files, doc_language=doc_language)

                st.write("🧩 **Module 02:** Building Chronological Timeline & exposing contradictions...")
                analysis_text = analyze_case_file(
                    extracted_text=intake_text,
                    case_title=case_title,
                    client_side=client_side,
                    court_level=court_level,
                )

                st.write("📚 **Module 03:** Mapping BNS/BNSS/IPC sections & researching precedents...")
                research_text = research_applicable_laws(
                    extracted_text=intake_text,
                    case_analysis=analysis_text,
                    law_framework=law_framework,
                    court_level=court_level,
                    client_side=client_side,
                )

                st.write("📄 **Module 04:** Generating court-ready Word (.docx) Case Brief...")
                docx_bytes = generate_case_brief_docx(
                    case_title=case_title,
                    court_level=court_level,
                    client_side=client_side,
                    law_framework=law_framework,
                    intake_text=intake_text,
                    analysis_text=analysis_text,
                    research_text=research_text,
                )

                status.update(label="✅ Case Analysis Complete — Brief Ready!", state="complete", expanded=False)

            tab1, tab2, tab3, tab4 = st.tabs([
                "📜 Translated Intake & Summary",
                "🕵️ Timeline & Contradictions",
                "⚖️ Applicable Laws & Judgments",
                "📥 Export Case Brief (.docx)",
            ])

            with tab1:
                st.markdown(intake_text)
            with tab2:
                st.markdown(analysis_text)
            with tab3:
                st.markdown(research_text)
            with tab4:
                st.success("Your court-ready Word Case Brief (.docx) has been generated.")
                safe_name = (case_title.strip().replace(" ", "_") if case_title else "NyayaAI_Case_Brief") + ".docx"
                st.download_button(
                    label="📥 Download Word Case Brief (.docx)",
                    data=docx_bytes,
                    file_name=safe_name,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
        except Exception as e:
            st.error(f"Error while analyzing case file: {e}")