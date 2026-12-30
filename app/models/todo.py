from datetime import datetime, timezone

from sqlmodel import Field, Relationship, SQLModel


class TodoList(SQLModel, table=True):
    __tablename__ = "todolists"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=100)
    user_id: str = Field(index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    items: list["TodoItem"] = Relationship(
        back_populates="todo_list",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class TodoItem(SQLModel, table=True):
    __tablename__ = "todoitems"

    id: int | None = Field(default=None, primary_key=True)
    list_id: int = Field(foreign_key="todolists.id", index=True)
    text: str = Field(min_length=1, max_length=255)
    is_done: bool = Field(default=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    todo_list: TodoList | None = Relationship(back_populates="items")
