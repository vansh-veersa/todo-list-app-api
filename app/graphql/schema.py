from typing import Any

import strawberry
from graphql import GraphQLError
from pydantic import BaseModel, ValidationError

from app.models.todo import TodoEntity
from app.repositories.todo_repository import TodoRepository
from app.schemas.todo import TodoCreate, TodoUpdate


def _repository(info: strawberry.Info) -> TodoRepository:
    return TodoRepository(info.context["session"])


def _not_found() -> GraphQLError:
    return GraphQLError("Todo not found", extensions={"code": "NOT_FOUND"})


def _validate[T: BaseModel](model: type[T], values: dict[str, Any]) -> T:
    try:
        return model(**values)
    except ValidationError as error:
        raise GraphQLError(
            "Invalid input",
            extensions={
                "code": "BAD_USER_INPUT",
                "fields": [
                    {"loc": list(item["loc"]), "msg": item["msg"], "type": item["type"]}
                    for item in error.errors()
                ],
            },
        ) from error


@strawberry.type
class Todo:

    id: int
    title: str
    description: str
    is_completed: bool

    @classmethod
    def from_entity(cls, entity: TodoEntity) -> "Todo":
        return cls(
            id=entity.id,
            title=entity.title,
            description=entity.description,
            is_completed=entity.is_completed,
        )


@strawberry.input
class TodoCreateInput:

    title: str
    description: str = ""


@strawberry.input
class TodoUpdateInput:

    title: str
    description: str
    is_completed: bool


@strawberry.type
class Query:

    @strawberry.field
    async def todos(self, info: strawberry.Info) -> list[Todo]:
        entities = await _repository(info).get_all()
        return [Todo.from_entity(entity) for entity in entities]

    @strawberry.field
    async def todo(self, info: strawberry.Info, id: int) -> Todo:
        entity = await _repository(info).get_by_id(id)

        if entity is None:
            raise _not_found()

        return Todo.from_entity(entity)


@strawberry.type
class Mutation:

    @strawberry.mutation
    async def create_todo(
        self,
        info: strawberry.Info,
        input: TodoCreateInput,
    ) -> Todo:
        data = _validate(TodoCreate, {
            "title": input.title,
            "description": input.description,
        })
        entity = await _repository(info).create(data)
        return Todo.from_entity(entity)

    @strawberry.mutation
    async def update_todo(
        self,
        info: strawberry.Info,
        id: int,
        input: TodoUpdateInput,
    ) -> Todo:
        data = _validate(TodoUpdate, {
            "title": input.title,
            "description": input.description,
            "is_completed": input.is_completed,
        })
        entity = await _repository(info).update(id, data)

        if entity is None:
            raise _not_found()

        return Todo.from_entity(entity)

    @strawberry.mutation
    async def delete_todo(self, info: strawberry.Info, id: int) -> bool:
        deleted = await _repository(info).delete(id)

        if not deleted:
            raise _not_found()

        return True


schema = strawberry.Schema(query=Query, mutation=Mutation)
