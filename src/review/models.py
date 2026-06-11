from enum import Enum

from pydantic import BaseModel, field_validator


class Severity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"


class ReviewIssue(BaseModel):
    file: str
    line: int
    severity: Severity
    category: str
    issue: str
    suggestion: str

    @field_validator("line")
    @classmethod
    def line_must_be_positive(cls, v):
        if v < 1:
            raise ValueError("Line number must be positive")
        return v


class ReviewReport(BaseModel):
    pr: str
    issues: list[ReviewIssue]
    cost_usd: float = 0.0
