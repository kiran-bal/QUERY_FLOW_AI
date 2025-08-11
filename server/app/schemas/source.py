from typing import Optional, Dict
from pydantic import BaseModel


class CreateSourceRequest(BaseModel):
    type: str = "text"
    title: str
    content: str
    meta: Optional[Dict] = None



