from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.auth import get_current_user_id
from app.db.session import get_session
from app.models.todo import TodoItem, TodoList
from app.schemas.todo import TodoItemCreate, TodoItemRead, TodoItemUpdate

router = APIRouter(tags=["Items"])


def _item_response(item: TodoItem) -> TodoItemRead:
    return TodoItemRead(
        id=item.id,
        list_id=item.list_id,
        text=item.text,
        is_done=item.is_done,
        created_at=item.created_at,
    )


@router.post(
    "/lists/{list_id}/items",
    response_model=TodoItemRead,
    status_code=status.HTTP_201_CREATED,
)
def add_item_to_list(
    list_id: int,
    item_in: TodoItemCreate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> TodoItemRead:
    todo_list = session.exec(
        select(TodoList).where(
            TodoList.id == list_id,
            TodoList.user_id == user_id,
        )
    ).first()
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found")

    item = TodoItem(list_id=list_id, text=item_in.text, is_done=False)
    session.add(item)
    session.commit()
    session.refresh(item)
    return _item_response(item)


@router.patch("/items/{item_id}", response_model=TodoItemRead)
def update_item(
    item_id: int,
    item_update: TodoItemUpdate,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> TodoItemRead:
    statement = select(TodoItem).join(TodoList).where(
        TodoItem.id == item_id,
        TodoList.user_id == user_id,
    )
    item = session.exec(statement).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    if item_update.text is not None:
        item.text = item_update.text
    if item_update.is_done is not None:
        item.is_done = item_update.is_done
    item.updated_at = datetime.now(timezone.utc)
    session.add(item)
    session.commit()
    session.refresh(item)
    return _item_response(item)


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
) -> None:
    statement = select(TodoItem).join(TodoList).where(
        TodoItem.id == item_id,
        TodoList.user_id == user_id,
    )
    item = session.exec(statement).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    session.delete(item)
    session.commit()
