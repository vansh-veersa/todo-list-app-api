from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import Base, engine
from app.models.todo import TodoEntity  # Registers the model with metadata
from app.api.todos import router as todos_router
from app.graphql.router import router as graphql_router

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create database tables during application startup
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    # Clean up database connections during shutdown
    await engine.dispose()

app = FastAPI(
    title="Todo API",
    description="Backend API for the Android Todo application",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(
    todos_router,
    prefix="/api"
)

app.include_router(
    graphql_router,
    prefix="/graphql"
)