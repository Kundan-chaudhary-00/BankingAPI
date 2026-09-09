from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId

from app.database.connection import get_database
from app.dependencies.auth import get_current_user
from app.schemas.account import AccountCreate, AccountResponse


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)

@router.post("/", response_model=AccountResponse)
async def create_account(
    account: AccountCreate,
    current_user=Depends(get_current_user),
    database=Depends(get_database)
):
    if account.account_type not in ["savings", "checking"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid account type"
        )

    account_count = await database.accounts.count_documents({})

    account_number = str(10000001 + account_count)

    account_data = {
        "owner_id": current_user["_id"],
        "account_number": account_number,
        "account_type": account.account_type,
        "balance": 0.0,
        "status": "active"
    }

    result = await database.accounts.insert_one(account_data)

    created_account = await database.accounts.find_one(
        {"_id": result.inserted_id}
    )

    return {
        "id": str(created_account["_id"]),
        "owner_id": str(created_account["owner_id"]),
        "account_number": created_account["account_number"],
        "account_type": created_account["account_type"],
        "balance": created_account["balance"],
        "status": created_account["status"]
    }