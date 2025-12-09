from typing import Optional
from sqlmodel import SQLModel, Field 

class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    vector: str  # comma-separated numeric vector (e.g. "1,0,0")

class ItemCreate(SQLModel):
    name: str
    vector: str
