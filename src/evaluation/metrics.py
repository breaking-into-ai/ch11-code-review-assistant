"""Precision and recall against a human-labeled dataset of diffs."""


def match(predicted, expected) -> bool:
    return (predicted.file == expected["file"]
            and abs(predicted.line - expected["line"]) <= 2
            and predicted.severity.value == expected["severity"])


def compute_pr(predicted: list, expected: list[dict]) -> tuple[float, float]:
    if not predicted and not expected:
        return 1.0, 1.0
    tp = sum(1 for p in predicted if any(match(p, e) for e in expected))
    precision = tp / len(predicted) if predicted else 0.0
    recall = tp / len(expected) if expected else 1.0
    return precision, recall
