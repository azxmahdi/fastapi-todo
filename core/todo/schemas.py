from datetime import datetime

from pydantic import BaseModel, Field


class BaseTaskSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str | None = Field(None, min_length=1, max_length=500)
    is_completed: bool = Field(False)


class TaskCreateSchema(BaseTaskSchema):
    pass


class TaskPutSchema(BaseTaskSchema):
    pass


class TaskPatchSchema(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=150)
    description: str | None = Field(None, min_length=1, max_length=500)
    is_completed: bool | None = None


class TaskResponseSchema(BaseTaskSchema):
    id: int = Field(...)
    created_date: datetime = Field(...)
    updated_date: datetime = Field(...)


class TaskListResponseSchema(BaseModel):
    items: list[TaskResponseSchema]
    total: int
    page: int
    page_size: int
    pages: int
    has_next: bool
    has_prev: bool
