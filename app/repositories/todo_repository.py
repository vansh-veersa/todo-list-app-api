from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import TodoEntity
from app.schemas.todo import TodoCreate, TodoUpdate

class TodoRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[TodoEntity]:

        result = await self.session.scalars(
            select(TodoEntity).order_by(TodoEntity.id)
        )

        return list(result.all())

    async def get_by_id(self, todo_id: int) -> TodoEntity | None:

        return await self.session.get(TodoEntity, todo_id)

    async def create(self, todo: TodoCreate) -> TodoEntity:

        entity = TodoEntity(**todo.model_dump())

        self.session.add(entity)

        await self.session.commit()

        await self.session.refresh(entity)

        return entity

    async def update(
        self,
        todo_id: int,
        todo: TodoUpdate
    ) -> TodoEntity | None:

        entity = await self.get_by_id(todo_id)

        if entity is None:
            return None

        for key, value in todo.model_dump().items():
            setattr(entity, key, value)

        await self.session.commit()

        await self.session.refresh(entity)

        return entity

    async def delete(self, todo_id: int) -> bool:

        entity = await self.get_by_id(todo_id)

        if entity is None:
            return False

        await self.session.delete(entity)

        await self.session.commit()

        return True