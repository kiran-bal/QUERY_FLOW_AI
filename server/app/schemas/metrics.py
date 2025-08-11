from pydantic import BaseModel


class RetrievalMetrics(BaseModel):
    started_at_ms: float
    duration_ms: float
    num_candidates: int
    num_selected: int



