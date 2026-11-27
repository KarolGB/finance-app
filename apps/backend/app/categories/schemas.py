from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from typing import Literal


class CategoriesOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    type: str
    icon: str | None = None
    color: str | None = None


class CreateCategory(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    type: Literal["income", "expense"] = "income"
    icon: str | None = Field(default=None, max_length=50)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")


class UpdateCategory(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    icon: str | None = Field(default=None, max_length=50)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
