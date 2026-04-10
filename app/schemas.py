from datetime import datetime

from pydantic import BaseModel, Field


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    day: str = Field(min_length=1, max_length=30)


class TodoUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    day: str | None = Field(default=None, min_length=1, max_length=30)


class TodoOut(BaseModel):
    id: int
    title: str
    description: str | None
    day: str
    created_at: datetime
