from pydantic import BaseModel, Field


class TransferCreate(BaseModel):
    from_account_id: str
    to_account_id: str
    amount: float = Field(gt=0)


class TransferResponse(BaseModel):
    message: str
    amount: float
    from_account_id: str
    to_account_id: str