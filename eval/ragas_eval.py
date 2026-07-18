"""
Runs a REAL RAGAS evaluation (faithfulness + answer_relevancy) over the
Golden_Dataset sheet produced by build_golden_dataset.py, and writes the
scores back into golden_dataset_evaluation.xlsx (Evaluation_Results sheet),
replacing the mock scores.

Requires an LLM judge + embedding model. Not run automatically -- wire up
credentials first:

    pip install ragas datasets langchain-openai

    # Option A: use OpenAI directly
    set OPENAI_API_KEY=sk-...

    # Option B: reuse this project's Perplexity key via an OpenAI-compatible
    # client (uncomment the ChatOpenAI(base_url=...) block below)

Run:
    venv/Scripts/python.exe eval/ragas_eval.py
"""

import os

import pandas as pd

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

XLSX_PATH = os.path.join(os.path.dirname(__file__), "golden_dataset_evaluation.xlsx")


def load_golden_dataset():
    df = pd.read_excel(XLSX_PATH, sheet_name="Golden_Dataset")
    # contexts were stored as "[1] ...\n[2] ...\n[3] ..." -- split back into a list
    df["contexts"] = df["contexts"].apply(
        lambda block: [line.split("] ", 1)[1] for line in block.splitlines() if "] " in line]
    )
    return df


def main():
    from datasets import Dataset
    from ragas import evaluate
    from ragas.metrics import answer_relevancy, faithfulness

    df = load_golden_dataset()
    dataset = Dataset.from_pandas(
        df[["question", "contexts", "answer", "ground_truth"]]
    )

    # By default ragas.evaluate() uses OpenAI (OPENAI_API_KEY) for the judge
    # LLM and embeddings. To point it at Perplexity's OpenAI-compatible API
    # instead, uncomment and pass llm=/embeddings= into evaluate() below:
    #
    # from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    # judge_llm = ChatOpenAI(
    #     model=os.environ.get("PERPLEXITY_MODEL", "sonar-pro"),
    #     api_key=os.environ["PERPLEXITY_API_KEY"],
    #     base_url="https://api.perplexity.ai",
    # )
    # Note: answer_relevancy also needs an embeddings model; Perplexity does
    # not serve one, so you'd still need an OPENAI_API_KEY (or another
    # embeddings provider) for that metric even if the judge LLM is swapped.

    result = evaluate(dataset, metrics=[faithfulness, answer_relevancy])
    scores_df = result.to_pandas()

    out_df = pd.DataFrame(
        {
            "id": df["id"],
            "condition": df["condition"],
            "question": df["question"],
            "faithfulness": scores_df["faithfulness"],
            "answer_relevancy": scores_df["answer_relevancy"],
        }
    )
    out_df["average_score"] = out_df[["faithfulness", "answer_relevancy"]].mean(axis=1).round(3)
    out_df["flag"] = out_df[["faithfulness", "answer_relevancy"]].min(axis=1).lt(0.75).map(
        {True: "REVIEW", False: "OK"}
    )

    with pd.ExcelWriter(XLSX_PATH, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        out_df.to_excel(writer, sheet_name="Evaluation_Results", index=False)

    print(out_df)
    print(f"\nUpdated {XLSX_PATH} with real RAGAS scores.")


if __name__ == "__main__":
    main()
