from typing import TypedDict

class AgentState(TypedDict, total=False):
    task: str
    dataset: str
    statistics: str
    analysis: str
    report: str
    feedback: str
    status: str
    attempts: int
    next_step: str
    previous_report: str
