from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CreateAccount(BaseModel):
    name: str
    type: Literal["cash", "bank", "savings", "investments"] = "bank"
    initial_balance: int = 0
    visibility: Literal["shared", "private"] = "shared"


class UpdateAccount(BaseModel):
    name: str | None
    type: Literal["cash", "bank", "savings", "investments"] | None = Field(
        default=None, min_length=1, max_length=20
    )
    visibility: Literal["shared", "private"] | None = Field(
        default=None, min_length=1, max_length=10
    )
