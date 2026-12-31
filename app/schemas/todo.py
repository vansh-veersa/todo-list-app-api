from pydantic import BaseModel, ConfigDict, Field

class TodoCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str = Field(
        default="",
        max_length=2000
    )

class TodoUpdate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str = Field(
        max_length=2000
    )

    is_completed: bool

class TodoRead(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    is_completed: bool