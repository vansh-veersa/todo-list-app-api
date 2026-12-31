from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.todo_repository import TodoRepository
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate

router = APIRouter(
    prefix="/todos",
    tags=["Todos"]
)

DbSession = Annotated[
    AsyncSession,
    Depends(get_db)
]

@router.get("", response_model=list[TodoRead])
async def get_todos(session: DbSession):

    repository = TodoRepository(session)

    return await repository.get_all()

@router.get("/{todo_id}", response_model=TodoRead)
async def get_todo(todo_id: int, session: DbSession):

    repository = TodoRepository(session)

    todo = await repository.get_by_id(todo_id)

    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    return todo

@router.post(
    "",
    response_model=TodoRead,
    status_code=status.HTTP_201_CREATED
)
async def create_todo(
    todo: TodoCreate,
    session: DbSession
):

    repository = TodoRepository(session)

    return await repository.create(todo)

@router.put("/{todo_id}", response_model=TodoRead)
async def update_todo(
    todo_id: int,
    todo: TodoUpdate,
    session: DbSession
):

    repository = TodoRepository(session)

    updated_todo = await repository.update(todo_id, todo)

    if updated_todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    return updated_todo

@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_todo(
    todo_id: int,
    session: DbSession
):

    repository = TodoRepository(session)

    deleted = await repository.delete(todo_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )