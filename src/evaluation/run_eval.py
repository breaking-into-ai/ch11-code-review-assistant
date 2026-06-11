"""Run before and after every prompt change. The prompt-evolution table is the story."""
import json
from pathlib import Path
from statistics import mean

from src.ingestion.github_client import DiffHunk
from src.rag.retriever import retrieve_relevant_standards
from src.review.analyzer import analyze_hunk
from .metrics import compute_pr


def main():
    dataset_dir = Path(__file__).parent / "dataset"
    precisions, recalls = [], []
    for path in sorted(dataset_dir.glob("*.json")):
        example = json.loads(path.read_text())
        hunk = DiffHunk(**example["hunk"])
        standards = retrieve_relevant_standards("\n".join(hunk.added_lines))
        predicted = analyze_hunk(hunk, standards)
        p, r = compute_pr(predicted, example["expected_issues"])
        precisions.append(p)
        recalls.append(r)
        print(f"{path.name:<24} precision={p:.2f} recall={r:.2f}")
    P, R = mean(precisions), mean(recalls)
    f1 = 2 * P * R / (P + R) if P + R else 0
    print(f"\nPrecision={P:.2%}  Recall={R:.2%}  F1={f1:.2%}")


if __name__ == "__main__":
    main()
