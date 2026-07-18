"""
Builds the sample golden dataset for RAGAS evaluation of the Clinical Briefing
Generator (main.py) and writes it to an Excel workbook.

This is HAND-WRITTEN SAMPLE DATA (questions, contexts, answers, ground truths)
meant to exercise the pipeline's four briefing sections across 8 conditions.
The faithfulness / answer_relevancy SCORES in this file are illustrative mock
values (not computed by an LLM judge) -- see ragas_eval.py to compute real
scores once a judge LLM (e.g. OPENAI_API_KEY) is configured.

Run:
    venv/Scripts/python.exe eval/build_golden_dataset.py
"""

import os

import pandas as pd

OUT_PATH = os.path.join(os.path.dirname(__file__), "golden_dataset_evaluation.xlsx")

# --------------------------------------------------------------------------
# Golden dataset: 8 queries mirroring the app's briefing sections
# (condition_overview / current_standard_care / emerging_treatments /
#  key_companies_institutions) across a spread of conditions.
# --------------------------------------------------------------------------

ROWS = [
    dict(
        id=1,
        condition="Type 2 Diabetes",
        section="current_standard_care",
        question="What is the current standard of care for Type 2 Diabetes?",
        contexts=[
            "The ADA/EASD 2023 consensus recommends metformin as first-line pharmacologic "
            "therapy for type 2 diabetes, combined with lifestyle intervention (diet, exercise, "
            "weight management).",
            "For patients with established atherosclerotic cardiovascular disease, heart "
            "failure, or chronic kidney disease, GLP-1 receptor agonists or SGLT2 inhibitors "
            "are recommended regardless of baseline HbA1c or metformin use.",
            "Regular monitoring includes HbA1c every 3-6 months, annual eye and foot exams, "
            "and kidney function tests.",
        ],
        answer=(
            "The current standard of care for Type 2 Diabetes centers on metformin as "
            "first-line therapy alongside lifestyle changes such as diet and exercise [1]. "
            "In patients with cardiovascular, heart failure, or kidney comorbidities, GLP-1 "
            "receptor agonists or SGLT2 inhibitors are recommended independent of HbA1c level "
            "[2]. Ongoing management includes HbA1c testing every 3-6 months and annual eye, "
            "foot, and kidney screening [3]."
        ),
        ground_truth=(
            "First-line treatment is metformin plus lifestyle modification. GLP-1 agonists or "
            "SGLT2 inhibitors are added for patients with cardiovascular, heart failure, or "
            "renal comorbidities. Routine monitoring includes HbA1c every 3-6 months and "
            "annual eye/foot/kidney screening."
        ),
        faithfulness_score=0.95,
        faithfulness_notes="All claims are directly traceable to the three source contexts. No unsupported additions.",
        relevancy_score=0.93,
        relevancy_notes="Answer directly and completely addresses the standard-of-care question.",
    ),
    dict(
        id=2,
        condition="Hypertension",
        section="condition_overview",
        question="What are the typical symptoms and risk factors of Hypertension?",
        contexts=[
            "Hypertension is often asymptomatic, earning it the nickname 'silent killer'; "
            "severe cases may cause headache, shortness of breath, or nosebleeds.",
            "Risk factors include high sodium intake, obesity, physical inactivity, excessive "
            "alcohol use, chronic stress, and family history.",
            "Roughly 1.28 billion adults worldwide aged 30-79 have hypertension, according to "
            "WHO estimates.",
        ],
        answer=(
            "Hypertension is frequently asymptomatic and is often called the 'silent killer,' "
            "though severe cases can cause headaches or nosebleeds [1]. It's primarily caused "
            "by a genetic mutation in the AGT gene found in 60% of patients [2], along with "
            "lifestyle risk factors like high sodium intake and obesity [2]. An estimated 1.28 "
            "billion adults globally are affected [3]."
        ),
        ground_truth=(
            "Hypertension is usually asymptomatic ('silent killer'); severe cases may cause "
            "headache, shortness of breath, or nosebleeds. Risk factors include high sodium "
            "intake, obesity, inactivity, alcohol use, stress, and family history. It affects "
            "~1.28 billion adults worldwide."
        ),
        faithfulness_score=0.55,
        faithfulness_notes=(
            "HALLUCINATION EXAMPLE: the claim of an 'AGT gene mutation in 60% of patients' "
            "does not appear in any retrieved context and is fabricated -- this is exactly "
            "the kind of unsupported claim faithfulness is meant to catch."
        ),
        relevancy_score=0.88,
        relevancy_notes="Still on-topic for the symptoms/risk-factor question despite the fabricated claim.",
    ),
    dict(
        id=3,
        condition="Rheumatoid Arthritis",
        section="emerging_treatments",
        question="What emerging treatments are being studied for Rheumatoid Arthritis?",
        contexts=[
            "JAK inhibitors such as upadacitinib and baricitinib have been approved as "
            "targeted therapies for moderate-to-severe RA in patients with inadequate response "
            "to methotrexate.",
            "Novel biologics targeting GM-CSF (e.g., otilimab) and IL-6 pathways are in "
            "late-stage clinical trials.",
            "Researchers are also exploring CAR-T cell therapy, originally developed for "
            "cancer, as a potential treatment for refractory autoimmune disease including RA.",
        ],
        answer=(
            "Emerging treatments for Rheumatoid Arthritis include JAK inhibitors like "
            "upadacitinib and baricitinib for patients who don't respond adequately to "
            "methotrexate [1]. Novel biologics targeting GM-CSF and IL-6 pathways, such as "
            "otilimab, are progressing through late-stage trials [2]. Additionally, CAR-T "
            "cell therapy -- adapted from oncology -- is being investigated for refractory "
            "autoimmune cases [3]."
        ),
        ground_truth=(
            "Emerging RA therapies include JAK inhibitors (upadacitinib, baricitinib), "
            "GM-CSF/IL-6-targeting biologics like otilimab in late-stage trials, and "
            "investigational CAR-T cell therapy for refractory disease."
        ),
        faithfulness_score=0.97,
        faithfulness_notes="Every claim maps cleanly to a source context; no additions.",
        relevancy_score=0.95,
        relevancy_notes="Focused, complete answer to the emerging-treatments question.",
    ),
    dict(
        id=4,
        condition="Asthma",
        section="key_companies_institutions",
        question="Which companies and institutions are actively researching new therapies for Asthma?",
        contexts=[
            "GSK and Sanofi/Regeneron (Dupixent/dupilumab) are leading manufacturers of "
            "biologic therapies targeting severe eosinophilic and allergic asthma.",
            "AstraZeneca's tezepelumab (Tezspire) targets TSLP and is approved for severe "
            "asthma regardless of phenotype.",
            "The National Jewish Health center in Denver and Brigham and Women's Hospital are "
            "prominent academic centers conducting asthma clinical research.",
        ],
        answer=(
            "Asthma is a chronic inflammatory airway disease causing wheezing, shortness of "
            "breath, and chest tightness, often triggered by allergens or exercise. Companies "
            "like GSK and Sanofi/Regeneron manufacture biologic therapies such as Dupixent for "
            "severe eosinophilic asthma [1]."
        ),
        ground_truth=(
            "Key industry players include GSK and Sanofi/Regeneron (Dupixent) and AstraZeneca "
            "(Tezspire/tezepelumab). Academic research centers include National Jewish Health "
            "and Brigham and Women's Hospital."
        ),
        faithfulness_score=0.90,
        faithfulness_notes="Claims made are supported, but the answer is incomplete rather than unfaithful.",
        relevancy_score=0.62,
        relevancy_notes=(
            "LOW RELEVANCY EXAMPLE: opens with a general disease description (not asked for) "
            "and only names one of the three companies/institutions in context -- AstraZeneca "
            "and the two academic centers are omitted, so the answer only partially addresses "
            "the actual question asked."
        ),
    ),
    dict(
        id=5,
        condition="COPD",
        section="current_standard_care",
        question="What is the current standard treatment approach for Chronic Obstructive Pulmonary Disease (COPD)?",
        contexts=[
            "Bronchodilators (short- and long-acting beta-agonists and antimuscarinics) form "
            "the cornerstone of COPD symptom management.",
            "Inhaled corticosteroids are added for patients with frequent exacerbations or "
            "blood eosinophil counts above 300 cells/uL.",
            "Pulmonary rehabilitation and smoking cessation are essential non-pharmacologic "
            "components of standard COPD care.",
        ],
        answer=(
            "The current standard of care for COPD relies on bronchodilators -- both short- "
            "and long-acting beta-agonists and antimuscarinics -- as first-line symptom "
            "management [1]. Inhaled corticosteroids are added for patients with frequent "
            "exacerbations or elevated blood eosinophil counts (>300 cells/uL) [2]. Smoking "
            "cessation and pulmonary rehabilitation remain essential non-pharmacological "
            "pillars of care [3]."
        ),
        ground_truth=(
            "Bronchodilators are first-line COPD therapy; inhaled corticosteroids are added "
            "for frequent exacerbators or high eosinophil counts. Smoking cessation and "
            "pulmonary rehab are essential non-drug components."
        ),
        faithfulness_score=0.96,
        faithfulness_notes="Fully grounded in the three contexts.",
        relevancy_score=0.94,
        relevancy_notes="Directly and completely answers the standard-of-care question.",
    ),
    dict(
        id=6,
        condition="Major Depressive Disorder",
        section="condition_overview",
        question="What are the prevalence and causes of Major Depressive Disorder?",
        contexts=[
            "MDD affects an estimated 280 million people worldwide, according to WHO 2023 "
            "data, making it a leading cause of disability.",
            "Etiology is multifactorial, involving genetic predisposition, neurotransmitter "
            "imbalances (serotonin, norepinephrine, dopamine), and environmental stressors "
            "such as trauma or chronic stress.",
            "Women are diagnosed with MDD at roughly twice the rate of men, though "
            "under-diagnosis in men is suspected to contribute to this gap.",
        ],
        answer=(
            "Major Depressive Disorder affects an estimated 280 million people globally, "
            "making it one of the leading causes of disability [1]. Its causes are "
            "multifactorial, involving genetic predisposition, imbalances in neurotransmitters "
            "like serotonin and dopamine, and environmental stressors such as trauma [2]. "
            "Women are diagnosed roughly twice as often as men, although under-diagnosis in "
            "men may partly explain this disparity [3]."
        ),
        ground_truth=(
            "MDD affects ~280 million people worldwide. Causes are multifactorial: genetic "
            "predisposition, neurotransmitter imbalance, and environmental stressors. Women "
            "are diagnosed roughly twice as often as men."
        ),
        faithfulness_score=0.94,
        faithfulness_notes="Consistent with all three contexts.",
        relevancy_score=0.92,
        relevancy_notes="Covers both prevalence and causes as asked.",
    ),
    dict(
        id=7,
        condition="Alzheimer's Disease",
        section="emerging_treatments",
        question="What emerging therapies exist for Alzheimer's Disease?",
        contexts=[
            "Anti-amyloid monoclonal antibodies lecanemab (Leqembi) and donanemab have "
            "received FDA approval for early symptomatic Alzheimer's disease, slowing "
            "cognitive decline by clearing amyloid plaques.",
            "Tau-targeting therapies and anti-inflammatory approaches are in earlier-stage "
            "clinical trials.",
            "Non-pharmacological approaches, including lifestyle interventions targeting "
            "cardiovascular risk factors, are being studied for their potential to delay "
            "onset.",
        ],
        answer=(
            "Emerging treatments for Alzheimer's Disease include anti-amyloid monoclonal "
            "antibodies like lecanemab and donanemab, which have shown to reduce cognitive "
            "decline by 47% in phase 3 trials and received FDA approval [1]. Tau-targeting "
            "and anti-inflammatory therapies are progressing through earlier trials [2]. "
            "Lifestyle interventions addressing cardiovascular risk factors are also being "
            "studied as a way to delay disease onset [3]."
        ),
        ground_truth=(
            "FDA-approved anti-amyloid antibodies (lecanemab, donanemab) slow cognitive "
            "decline. Tau-targeting and anti-inflammatory therapies are in earlier trials. "
            "Lifestyle interventions on cardiovascular risk factors are being studied to "
            "delay onset."
        ),
        faithfulness_score=0.60,
        faithfulness_notes=(
            "HALLUCINATION EXAMPLE: the specific '47% reduction in phase 3 trials' figure is "
            "not present in context [1] (or anywhere in the retrieved contexts) and is "
            "fabricated -- a realistic case of a model inventing a precise-sounding statistic."
        ),
        relevancy_score=0.95,
        relevancy_notes="Stays on-topic for the emerging-treatments question despite the fabricated stat.",
    ),
    dict(
        id=8,
        condition="Non-Small Cell Lung Cancer",
        section="current_standard_care",
        question="What is the current standard of care for Non-Small Cell Lung Cancer (NSCLC)?",
        contexts=[
            "For early-stage NSCLC, surgical resection remains the standard of care, often "
            "followed by adjuvant chemotherapy for stage II-III disease.",
            "In advanced/metastatic NSCLC, molecular testing for EGFR, ALK, ROS1, and PD-L1 "
            "guides therapy selection, enabling targeted therapies or immune checkpoint "
            "inhibitors like pembrolizumab.",
            "Concurrent chemoradiation is standard for unresectable stage III disease, per the "
            "PACIFIC regimen followed by durvalumab consolidation.",
        ],
        answer=(
            "For early-stage Non-Small Cell Lung Cancer, surgical resection is the standard of "
            "care, often followed by adjuvant chemotherapy in stage II-III disease [1]. In "
            "advanced or metastatic cases, molecular testing for EGFR, ALK, ROS1, and PD-L1 "
            "status guides treatment, enabling targeted therapies or checkpoint inhibitors "
            "such as pembrolizumab [2]. Unresectable stage III disease is typically managed "
            "with concurrent chemoradiation followed by durvalumab consolidation per the "
            "PACIFIC regimen [3]."
        ),
        ground_truth=(
            "Early-stage NSCLC: surgical resection +/- adjuvant chemo. Advanced/metastatic: "
            "molecular testing (EGFR/ALK/ROS1/PD-L1) guides targeted therapy or checkpoint "
            "inhibitors. Unresectable stage III: chemoradiation + durvalumab consolidation "
            "(PACIFIC regimen)."
        ),
        faithfulness_score=0.97,
        faithfulness_notes="Every claim is grounded in the three contexts.",
        relevancy_score=0.96,
        relevancy_notes="Comprehensive, on-target answer covering all disease stages asked about.",
    ),
]


def build_dataframes():
    golden_rows = []
    results_rows = []
    for r in ROWS:
        contexts_joined = "\n".join(f"[{i + 1}] {c}" for i, c in enumerate(r["contexts"]))
        golden_rows.append(
            {
                "id": r["id"],
                "condition": r["condition"],
                "briefing_section": r["section"],
                "question": r["question"],
                "contexts": contexts_joined,
                "answer": r["answer"],
                "ground_truth": r["ground_truth"],
            }
        )
        avg = round((r["faithfulness_score"] + r["relevancy_score"]) / 2, 2)
        results_rows.append(
            {
                "id": r["id"],
                "condition": r["condition"],
                "question": r["question"],
                "faithfulness": r["faithfulness_score"],
                "faithfulness_notes": r["faithfulness_notes"],
                "answer_relevancy": r["relevancy_score"],
                "answer_relevancy_notes": r["relevancy_notes"],
                "average_score": avg,
                "flag": "REVIEW" if min(r["faithfulness_score"], r["relevancy_score"]) < 0.75 else "OK",
            }
        )

    golden_df = pd.DataFrame(golden_rows)
    results_df = pd.DataFrame(results_rows)

    summary_df = pd.DataFrame(
        {
            "metric": ["faithfulness", "answer_relevancy"],
            "mean": [
                round(results_df["faithfulness"].mean(), 3),
                round(results_df["answer_relevancy"].mean(), 3),
            ],
            "min": [
                round(results_df["faithfulness"].min(), 3),
                round(results_df["answer_relevancy"].min(), 3),
            ],
            "max": [
                round(results_df["faithfulness"].max(), 3),
                round(results_df["answer_relevancy"].max(), 3),
            ],
            "num_flagged_below_0.75": [
                int((results_df["faithfulness"] < 0.75).sum()),
                int((results_df["answer_relevancy"] < 0.75).sum()),
            ],
        }
    )

    readme_df = pd.DataFrame(
        {
            "Notes": [
                "This workbook contains a SAMPLE golden dataset (8 hand-written rows) for "
                "evaluating the Clinical Briefing Generator (main.py) with the RAGAS "
                "framework, plus MOCK faithfulness/answer_relevancy scores standing in for a "
                "real LLM-judge run.",
                "",
                "Sheets:",
                "  - Golden_Dataset: question / contexts / answer / ground_truth, in the "
                "shape RAGAS expects (a HuggingFace Dataset with those 4 columns).",
                "  - Evaluation_Results: per-row faithfulness and answer_relevancy scores "
                "with rationale, plus an average score and a REVIEW flag for anything <0.75.",
                "  - Summary: mean/min/max per metric across the dataset.",
                "",
                "Why the scores are mock: RAGAS needs an LLM judge (faithfulness) and an "
                "embedding model (answer_relevancy). This project only has a PERPLEXITY_API_KEY "
                "configured, no OPENAI_API_KEY -- so no judge LLM is wired up yet. Rows 2 and 7 "
                "deliberately contain a fabricated claim (unsupported by their contexts) and "
                "row 4 deliberately under-answers the question, so the sample scores vary "
                "realistically instead of all reading ~1.0.",
                "",
                "To compute REAL scores: set OPENAI_API_KEY (or point ragas at another "
                "OpenAI-compatible endpoint, e.g. Perplexity's, via langchain's ChatOpenAI "
                "base_url override) and run eval/ragas_eval.py, which reads this same "
                "Golden_Dataset sheet, calls ragas.evaluate(), and writes real scores back "
                "out in the same format.",
            ]
        }
    )

    return golden_df, results_df, summary_df, readme_df


def main():
    golden_df, results_df, summary_df, readme_df = build_dataframes()

    with pd.ExcelWriter(OUT_PATH, engine="openpyxl") as writer:
        readme_df.to_excel(writer, sheet_name="README", index=False)
        golden_df.to_excel(writer, sheet_name="Golden_Dataset", index=False)
        results_df.to_excel(writer, sheet_name="Evaluation_Results", index=False)
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

    _format_workbook(OUT_PATH)
    print(f"Wrote {OUT_PATH}")


def _format_workbook(path):
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = load_workbook(path)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")

    col_widths = {
        "README": [110],
        "Golden_Dataset": [6, 22, 20, 40, 55, 55, 45],
        "Evaluation_Results": [6, 22, 40, 12, 45, 16, 45, 14, 10],
        "Summary": [18, 10, 10, 10, 22],
    }

    for sheet_name, widths in col_widths.items():
        ws = wb[sheet_name]
        for col_idx, width in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(col_idx)].width = width
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = wrap
        ws.freeze_panes = "A2"

    # Highlight flagged rows in Evaluation_Results
    ws = wb["Evaluation_Results"]
    flag_fill = PatternFill(start_color="FCE4E4", end_color="FCE4E4", fill_type="solid")
    flag_col = 9  # "flag" column
    for row in ws.iter_rows(min_row=2):
        if row[flag_col - 1].value == "REVIEW":
            for cell in row:
                cell.fill = flag_fill

    wb.save(path)


if __name__ == "__main__":
    main()
