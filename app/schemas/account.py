from pydantic import BaseModel


class AccountCreate(BaseModel):
    account_type: str

class AccountResponse(BaseModel):
    id: str
    owner_id: str
    account_number: str
    account_type: str
    balance: float
    status: str