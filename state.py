from typing import TypedDict


class CodeState(TypedDict):
    code: str
    language: str
    analysis: str
    summary: str
    explanation: str
    bugs: str
    final_report: str
    question: str
    project_path: str
    retrieved_context: str
    retrieved_sources: list[str]
