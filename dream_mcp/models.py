from pydantic import BaseModel


class DreamCreate(BaseModel):
    text: str


class DreamOut(BaseModel):
    id: str
    text: str
    created_at: int

