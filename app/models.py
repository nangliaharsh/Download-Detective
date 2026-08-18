from pydantic import BaseModel, Field
from typing import Optional, Literal

class ScanRequest(BaseModel):
    root: str

class ActionRequest(BaseModel):
    action: Literal["archive", "organize", "delete"]
    paths: list[str] = Field(default_factory=list)

class UndoRequest(BaseModel):
    action_id: Optional[int] = None
