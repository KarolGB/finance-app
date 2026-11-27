from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import model_validator


class CreateTransaction(BaseModel):
    type: Literal["income", "expense", "transfer"]
    amount: int = Field(gt=0)
    account_id: UUID
    to_account_id: UUID | None = None
    category_id: UUID | None = None
    title: str = Field(min_length=1, max_length=120)
    notes: str | None = None
    occurred_at: datetime | None = None

    @model_validator(mode="after")
    def check_transaction_shape(self):
        if self.type == "transfer":
            if self.to_account_id is None:
                raise ValueError("A transfer needs a destination account")

            if self.to_account_id == self.account_id:
                raise ValueError("Source and destination must be different")

            if self.category_id is not None:
                raise ValueError("A transfer can't have a category")
        else:
            if self.to_account_id is not None:
                raise ValueError("Only transfers have a destination account")

        return self


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    type: str
    amount: int
    account_id: UUID
    to_account_id: UUID | None = None
    category_id: UUID | None = None
    title: str
    notes: str | None = None
    occurred_at: datetime
    created_by: UUID | None = None
