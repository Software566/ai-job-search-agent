from typing import TypedDict


class ReviewState(TypedDict, total=False):
    repository: str
    files: list[str]
    diff: str
    findings: list[dict[str, str]]
    summary: str
    error: str
