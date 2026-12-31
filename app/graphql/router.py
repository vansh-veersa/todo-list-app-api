from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import GraphQLRouter

from app.core.database import get_db
from app.graphql.schema import schema


async def get_context(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, AsyncSession]:
    return {"session": session}


router = GraphQLRouter(
    schema=schema,
    context_getter=get_context,
    graphql_ide="graphiql",
    tags=["GraphQL"],
)
