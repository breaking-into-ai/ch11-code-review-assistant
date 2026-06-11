"""LLM analysis with structured output, validation, and model routing."""
import json

from openai import OpenAI

import config
from .models import ReviewIssue
from .prompts import SYSTEM_PROMPT, USER_TEMPLATE

client = OpenAI()


def route_to_model(hunk) -> str:
    """Security-sensitive or large hunks get the stronger model."""
    lines_changed = len(hunk.added_lines) + len(hunk.removed_lines)
    sensitive = any(kw in hunk.file_path.lower() for kw in config.SECURITY_KEYWORDS)
    if sensitive or lines_changed > config.LARGE_HUNK_LINES:
        return config.OPENAI_MODEL_STRONG
    return config.OPENAI_MODEL_FAST


def analyze_hunk(hunk, standards: list[str]) -> list[ReviewIssue]:
    diff_text = "\n".join(["+" + l for l in hunk.added_lines]
                          + ["-" + l for l in hunk.removed_lines])
    response = client.chat.completions.create(
        model=route_to_model(hunk),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(standards="\n---\n".join(standards))},
            {"role": "user", "content": USER_TEMPLATE.format(file_path=hunk.file_path,
                                                             diff_hunk=diff_text)},
        ],
        response_format={"type": "json_object"},
        temperature=0.1,  # low temperature for factual analysis
    )
    raw = json.loads(response.choices[0].message.content)
    issues = raw if isinstance(raw, list) else raw.get("issues", [])
    validated = []
    for issue in issues:
        try:
            validated.append(ReviewIssue(**issue))
        except Exception:
            continue  # log in production; never crash on one bad item
    return validated
