from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.core.auth import get_current_user_id
from app.db.session import get_session
from app.models.todo import TodoItem, TodoList
from app.schemas.todo import (
    TodoItemRead,
    TodoListCreate,
    TodoListDetailRead,
    TodoListRead,
    TodoListUpdate,
)

router = APIRouter(prefix="/lists", tags=["Lists"])


def _item_response(item: TodoItem) -> TodoItemRead:
    return TodoItemRead(
        id=item.id,
        list_id=item.list_id,
        text=item.text,
        is_done=item.is_done,
        created_at=item.created_at,
    )


def _list_response(todo_list: TodoList) -> TodoListRead:
    open_count = sum(not item.is_done for item in todo_list.items)
    return TodoListRead(
        id=todo_list.id,
        title=todo_list.title,
        user_id=todo_list.user_id,
        created_at=todo_list.created_at,
        open_items_count=open_count,
        total_items_count=len(todo_list.items),
    )


@router.get("", response_model=list[TodoListRead])
def get_user_lists(
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> list[TodoListRead]:
    statement = (
        select(TodoList)
        .where(TodoList.user_id == user_id)
        .options(selectinload(TodoList.items))
        .order_by(TodoList.created_at.desc())
    )
    return [_list_response(todo_list) for todo_list in session.exec(statement).all()]


@router.post(
    "",
    response_model=TodoListRead,
    status_code=status.HTTP_201_CREATED,
)
def create_list(
    list_in: TodoListCreate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> TodoListRead:
    todo_list = TodoList(title=list_in.title, user_id=user_id)
    session.add(todo_list)
    session.commit()
    session.refresh(todo_list)
    return _list_response(todo_list)


@router.get("/{list_id}", response_model=TodoListDetailRead)
def get_list_detail(
    list_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> TodoListDetailRead:
    statement = (
        select(TodoList)
        .where(TodoList.id == list_id, TodoList.user_id == user_id)
        .options(selectinload(TodoList.items))
    )
    todo_list = session.exec(statement).first()
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found")

    return TodoListDetailRead(
        **_list_response(todo_list).model_dump(),
        items=[_item_response(item) for item in todo_list.items],
    )


@router.patch("/{list_id}", response_model=TodoListRead)
def rename_list(
    list_id: int,
    list_update: TodoListUpdate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> TodoListRead:
    statement = (
        select(TodoList)
        .where(TodoList.id == list_id, TodoList.user_id == user_id)
        .options(selectinload(TodoList.items))
    )
    todo_list = session.exec(statement).first()
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found")

    todo_list.title = list_update.title
    todo_list.updated_at = datetime.now(timezone.utc)
    session.add(todo_list)
    session.commit()
    session.refresh(todo_list)
    return _list_response(todo_list)


@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_list(
    list_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> None:
    statement = select(TodoList).where(
        TodoList.id == list_id,
        TodoList.user_id == user_id,
    )
    todo_list = session.exec(statement).first()
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found")

    session.delete(todo_list)
    session.commit()
