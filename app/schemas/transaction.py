from pydantic import BaseModel, Field


class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)


class TransactionResponse(BaseModel):
    id: str
    account_id: str
    type: str
    amount: float
    balance_after: float