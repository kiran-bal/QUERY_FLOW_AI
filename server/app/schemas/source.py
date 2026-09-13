
from pydantic import BaseModel


class CreateSourceRequest(BaseModel):
    type: str = "text"
    title: str
    content: str
    meta: dict | None = None



