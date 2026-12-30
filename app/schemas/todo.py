from datetime import datetime

from pydantic import field_validator
from sqlmodel import Field, SQLModel


class TodoListCreate(SQLModel):
    title: str = Field(min_length=1, max_length=100)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be blank")
        return value


class TodoListUpdate(TodoListCreate):
    pass


class TodoItemCreate(SQLModel):
    text: str = Field(min_length=1, max_length=255)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Item text cannot be blank")
        return value


class TodoItemUpdate(SQLModel):
    text: str | None = Field(default=None, min_length=1, max_length=255)
    is_done: bool | None = None

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Item text cannot be blank")
        return value


class TodoItemRead(SQLModel):
    id: int
    list_id: int
    text: str
    is_done: bool
    created_at: datetime


class TodoListRead(SQLModel):
    id: int
    title: str
    user_id: str
    created_at: datetime
    open_items_count: int
    total_items_count: int


class TodoListDetailRead(TodoListRead):
    items: list[TodoItemRead] = Field(default_factory=list)


class PublicConfig(SQLModel):
    auth0_domain: str
    auth0_client_id: str
    auth0_api_audience: str
