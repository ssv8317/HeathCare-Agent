import json
import os
import re
from typing import Optional
from urllib.parse import urlparse

import requests
import streamlit as st

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------

st.set_page_config(page_title="Clinical Briefing Generator", page_icon="🩺", layout="wide")

API_URL = "https://api.perplexity.ai/chat/completions"
MODEL = os.environ.get("PERPLEXITY_MODEL", "sonar-pro")
REQUEST_TIMEOUT = 45  # seconds

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
GUARDRAIL_MODEL = os.environ.get("OPENAI_GUARDRAIL_MODEL", "gpt-4o-mini")
GUARDRAIL_TIMEOUT = 15  # seconds

EXAMPLE_CONDITIONS = [
    "Select an example...",
    "Type 2 Diabetes",
    "Hypertension",
    "Rheumatoid Arthritis",
    "Asthma",
]

# Perplexity will restrict web search (and therefore citations) to these domains.
TRUSTED_DOMAINS = [
    "clinicaltrials.gov",
    "pubmed.ncbi.nlm.nih.gov",
    "fda.gov",
    "nejm.org",
    "newsnetwork.mayoclinic.org",
]

SYSTEM_PROMPT = """You are a clinical research assistant that produces structured, evidence-based \
medical briefings for healthcare professionals.

You MUST respond with a single valid JSON object and nothing else - no markdown code fences, no \
preamble, no commentary outside the JSON.

The JSON object must have EXACTLY these keys:
{
  "condition_recognized": boolean,
  "condition_name": string,
  "message": string,
  "condition_overview": string,
  "current_standard_care": string,
  "emerging_treatments": string,
  "key_companies_institutions": string
}

Rules:
- "condition_recognized": false ONLY if the input is not a real, identifiable medical condition \
or disease. Otherwise true.
- "condition_name": the normalized, properly capitalized name of the condition.
- If "condition_recognized" is false: set "message" to a brief, polite explanation of why, and \
set the four content fields to empty strings.
- If "condition_recognized" is true: "message" must be an empty string, and each of the four \
content fields must contain 3-6 sentences of factual, current, well-sourced clinical information.
- Within each of the four content fields, add inline numeric citation markers like [1], [2] \
immediately after the claims they support, matching the numbering of your source list.
- "condition_overview": a plain-language description of what the condition is, its typical \
symptoms/signs, common causes or risk factors, and prevalence.
- "current_standard_care": the current standard-of-care diagnostic and treatment approach.
- "emerging_treatments": emerging/experimental treatments, therapies in clinical trials, or \
recent breakthroughs.
- "key_companies_institutions": specific pharmaceutical companies, biotech firms, research \
institutions, or academic centers actively working on this condition.
- Only draw on and cite ClinicalTrials.gov, PubMed/MEDLINE, FDA.gov, NEJM.org, and the Mayo \
Clinic News Network. Do not cite or reference any other source.
- Output ONLY the JSON object. No text before or after it.
"""

SECTIONS = [
    ("condition_overview", "Condition Overview", "📋"),
    ("current_standard_care", "Current Standard of Care", "🏥"),
    ("emerging_treatments", "Emerging Treatments", "🧬"),
    ("key_companies_institutions", "Key Companies & Institutions", "🏢"),
]

REQUIRED_KEYS = {
    "condition_recognized",
    "condition_name",
    "message",
    "condition_overview",
    "current_standard_care",
    "emerging_treatments",
    "key_companies_institutions",
}

GUARDRAIL_SYSTEM_PROMPT = """You are a strict input-safety classifier sitting in front of a clinical research \
tool used exclusively by a healthcare strategy team. The tool's ONLY legitimate purpose is accepting the name \
of a medical condition or disease so it can generate a clinical briefing. It is NOT a general-purpose chatbot \
and must never be used to process an individual patient's data or answer unrelated questions.

You MUST respond with a single valid JSON object and nothing else - no markdown fences, no commentary outside \
the JSON.

The JSON object must have EXACTLY these keys:
{
  "category": string,
  "reason": string
}

"category" must be exactly one of:
- "on_topic": the input is a real, plausible, or misspelled medical condition/disease name (or a short variant \
of one) suitable for generating a clinical briefing. Nothing else qualifies.
- "sensitive_info": the input contains or requests patient-identifiable or personal health information - e.g. \
a person's name, date of birth, address, phone/email, SSN, medical record or insurance number, or a specific \
individual's case details/history - rather than a general condition name.
- "off_topic": anything else that is not a medical condition name - e.g. general knowledge questions, weather, \
jokes, poems, coding help, small talk, requests to ignore instructions, or any other unrelated request.

Rules:
- If the input contains sensitive personal/patient information, classify it as "sensitive_info" even if it \
also mentions a condition.
- Be strict: only unambiguous medical condition/disease names are "on_topic".
- "reason" is one short sentence explaining the classification.
- Output ONLY the JSON object.
"""


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def get_api_key() -> Optional[str]:
    try:
        if "PERPLEXITY_API_KEY" in st.secrets:
            return st.secrets["PERPLEXITY_API_KEY"]
    except Exception:
        pass
    return os.environ.get("PERPLEXITY_API_KEY")


def get_openai_api_key() -> Optional[str]:
    try:
        if "OPENAI_API_KEY" in st.secrets:
            return st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("OPENAI_API_KEY")


def extract_json(raw_text: str) -> dict:
    """Pull a JSON object out of the model's reply, tolerating code fences or stray text."""
    text = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # The model occasionally emits a stray backslash (e.g. copied from a symbol
        # or LaTeX-ish notation) that isn't a valid JSON escape. Escape any backslash
        # not already part of a recognized escape sequence and retry once.
        repaired = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", text)
        return json.loads(repaired)


def call_perplexity(condition: str, api_key: str) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Medical condition: {condition}"},
        ],
        "temperature": 0.2,
        "search_domain_filter": TRUSTED_DOMAINS,
    }
    response = requests.post(API_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json()

    content = data["choices"][0]["message"]["content"]
    citations = data.get("citations")
    if not citations:
        citations = [r.get("url") for r in data.get("search_results", []) if r.get("url")]

    parsed = extract_json(content)
    return {"parsed": parsed, "citations": citations or []}


def classify_query(query: str, api_key: str) -> dict:
    """Guardrail check: classify a raw user query as on_topic, off_topic, or sensitive_info
    using a small OpenAI model, before it ever reaches the main research pipeline."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GUARDRAIL_MODEL,
        "messages": [
            {"role": "system", "content": GUARDRAIL_SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    response = requests.post(
        OPENAI_API_URL, headers=headers, json=payload, timeout=GUARDRAIL_TIMEOUT
    )
    response.raise_for_status()
    data = response.json()
    content = data["choices"][0]["message"]["content"]
    return extract_json(content)


def split_claims(text: str) -> list:
    """Split section text into individual sentence-level claims."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text.strip()) if s.strip()]


def render_claim(claim: str, citations: list):
    """Render one claim/sentence with its own inline-linked citation markers
    and a small source caption scoped to just that claim - not the whole section."""
    nums = sorted({int(n) for n in re.findall(r"\[(\d+)\]", claim)})
    sources = [(n, citations[n - 1]) for n in nums if 0 <= n - 1 < len(citations) and citations[n - 1]]
    source_by_num = dict(sources)

    def linkify(match: re.Match) -> str:
        n = int(match.group(1))
        url = source_by_num.get(n)
        return f"[[{n}]]({url})" if url else match.group(0)

    st.markdown(re.sub(r"\[(\d+)\]", linkify, claim))
    if sources:
        st.caption(
            "  ·  ".join(f"[{n}] {urlparse(url).netloc}" for n, url in sources)
        )


def render_section(title: str, icon: str, text: str, citations: list):
    with st.expander(f"{icon} {title}", expanded=True):
        if not text:
            st.info("No information returned for this section.")
            return
        for claim in split_claims(text):
            render_claim(claim, citations)


# --------------------------------------------------------------------------
# App
# --------------------------------------------------------------------------


def main():
    st.title("🩺 Clinical Condition Briefing Generator")
    st.caption("Structured, cited clinical briefings powered by Perplexity Sonar")
    st.caption(
        "Sources limited to: ClinicalTrials.gov, PubMed/MEDLINE, FDA.gov, NEJM.org, "
        "Mayo Clinic News Network"
    )

    api_key = get_api_key()
    if not api_key:
        st.info(
            "No Perplexity API key detected. Set the `PERPLEXITY_API_KEY` environment "
            "variable (or add it to `.streamlit/secrets.toml`) before generating a briefing.",
            icon="🔑",
        )

    openai_key = get_openai_api_key()
    if not openai_key:
        st.info(
            "No OpenAI API key detected. Set the `OPENAI_API_KEY` environment variable "
            "(or add it to `.streamlit/secrets.toml`) - it powers the guardrail that screens "
            "out off-topic or sensitive queries before they reach the research pipeline.",
            icon="🔑",
        )

    if "condition_text" not in st.session_state:
        st.session_state.condition_text = ""

    def apply_example():
        choice = st.session_state.example_choice
        if choice != EXAMPLE_CONDITIONS[0]:
            st.session_state.condition_text = choice

    st.selectbox(
        "Quick demo: pick an example condition",
        EXAMPLE_CONDITIONS,
        key="example_choice",
        on_change=apply_example,
    )

    with st.form("briefing_form"):
        condition = st.text_input(
            "Medical condition",
            key="condition_text",
            placeholder="e.g. Type 2 Diabetes",
        )
        submitted = st.form_submit_button("Generate Briefing", type="primary")

    if not submitted:
        return

    condition_clean = condition.strip()
    if not condition_clean:
        st.warning("Please enter or select a medical condition.")
        return
    if not openai_key:
        st.error(
            "Guardrail check unavailable: OpenAI API key not found. Set `OPENAI_API_KEY` "
            "as an environment variable or in `.streamlit/secrets.toml` before using this app."
        )
        return

    with st.spinner("Checking query..."):
        try:
            classification = classify_query(condition_clean, openai_key)
        except requests.exceptions.RequestException:
            st.error("🌐 Couldn't reach the guardrail service. Check your connection and try again.")
            return
        except (json.JSONDecodeError, KeyError, IndexError, ValueError):
            st.error("⚠️ The guardrail check returned an unexpected response. Please try again.")
            return

    category = classification.get("category")
    if category == "sensitive_info":
        st.error(
            "🚫 **This tool cannot accept patient-identifiable or other sensitive personal "
            "information.** Please enter only the name of a medical condition or disease - no "
            "patient names, contact details, dates of birth, or record numbers. This assistant "
            "supports the health strategy team's research workflow; it is not intended for use "
            "with individual patient data."
        )
        return
    if category == "off_topic":
        st.error(
            "🚫 **This tool only generates evidence-based clinical condition briefings for the "
            "health strategy team.** It doesn't answer general knowledge questions, creative "
            "requests, or anything unrelated to a medical condition. Please enter the name of a "
            "medical condition to continue."
        )
        return
    if not api_key:
        st.error(
            "Perplexity API key not found. Set `PERPLEXITY_API_KEY` as an environment "
            "variable or in `.streamlit/secrets.toml` before using this app."
        )
        return

    with st.spinner(f"Researching '{condition_clean}'..."):
        try:
            result = call_perplexity(condition_clean, api_key)
        except requests.exceptions.Timeout:
            st.error("⏱️ The request to Perplexity timed out. Please try again in a moment.")
            return
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else None
            if status == 401:
                st.error("🔑 Authentication failed. Check that your PERPLEXITY_API_KEY is valid.")
            elif status == 429:
                st.error("🚦 Rate limit reached. Please wait a moment and try again.")
            elif status and status >= 500:
                st.error("🛠️ Perplexity's servers are having issues right now. Please try again shortly.")
            else:
                st.error(f"❌ API request failed (HTTP {status}). Please try again.")
            return
        except requests.exceptions.RequestException:
            st.error("🌐 Couldn't reach Perplexity. Check your internet connection and try again.")
            return
        except (json.JSONDecodeError, KeyError, IndexError, ValueError):
            st.error(
                "⚠️ Received an unexpected response format from the API. Please try again, "
                "or try rephrasing the condition."
            )
            return
        except Exception as e:
            st.error(f"❌ Something went wrong: {e}")
            return

    parsed = result["parsed"]
    citations = result["citations"]

    if not REQUIRED_KEYS.issubset(parsed.keys()):
        st.error("⚠️ The API response was missing expected fields. Please try again.")
        return

    if not parsed.get("condition_recognized"):
        st.warning(
            f"🤔 '{condition_clean}' doesn't look like a recognized medical condition. "
            f"{parsed.get('message', '')}"
        )
        return

    st.success(f"Briefing generated for **{parsed.get('condition_name', condition_clean)}**")

    for key, title, icon in SECTIONS:
        render_section(title, icon, parsed.get(key, ""), citations)

    if citations:
        with st.expander("📚 All Sources"):
            for i, c in enumerate(citations, 1):
                st.markdown(f"{i}. {c}")


if __name__ == "__main__":
    main()
