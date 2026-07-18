# Clinical Briefing Generator

A Streamlit app that generates structured, cited clinical briefings for a given medical condition, aimed at a healthcare strategy team's research workflow.
 live url : https://heathcare.streamlit.app/

## How it works

1. **Guardrail check** – the raw query is first classified by an OpenAI model (`gpt-4o-mini` by default) as `on_topic`, `off_topic`, or `sensitive_info`, so the tool refuses unrelated requests or anything containing patient-identifiable information.
2. **Research** – on-topic conditions are sent to Perplexity (`sonar-pro` by default), which is restricted to searching only trusted domains: ClinicalTrials.gov, PubMed/MEDLINE, FDA.gov, NEJM.org, and the Mayo Clinic News Network.
3. **Briefing** – the model returns a structured JSON briefing with four sections (condition overview, current standard of care, emerging treatments, key companies/institutions), each with inline numeric citations rendered as clickable source links.

## Setup

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your keys:

```bash
PERPLEXITY_API_KEY=your_perplexity_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

(`PERPLEXITY_API_KEY` powers the research pipeline; `OPENAI_API_KEY` powers the guardrail classifier. Both can also be set via Streamlit's `.streamlit/secrets.toml`.)

## Run

```bash
streamlit run main.py
```

## Evaluation

The `eval/` folder contains a RAGAS-based evaluation of the briefing pipeline:

- `build_golden_dataset.py` – builds a hand-written golden dataset (8 sample queries across the four briefing sections) into `golden_dataset_evaluation.xlsx`, with illustrative mock scores.
- `ragas_eval.py` – runs a real RAGAS evaluation (faithfulness + answer relevancy) over that dataset using an LLM judge, replacing the mock scores. Requires `pip install ragas datasets langchain-openai` and an `OPENAI_API_KEY`.

```bash
python eval/build_golden_dataset.py
python eval/ragas_eval.py
```
