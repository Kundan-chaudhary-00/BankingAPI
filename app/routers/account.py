from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId

from app.database.connection import get_database
from app.dependencies.auth import get_current_user
from app.schemas.account import AccountCreate, AccountResponse
from app.schemas.transaction import TransactionCreate, TransactionResponse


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
    
@router.post(
    "/{account_id}/deposit",
    response_model=TransactionResponse
)
async def deposit(
    account_id: str,
    transaction: TransactionCreate,
    current_user=Depends(get_current_user),
    database=Depends(get_database)
):
    try:
        object_id = ObjectId(account_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

    account = await database.accounts.find_one({
        "_id": object_id,
        "owner_id": current_user["_id"]
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account["status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    new_balance = account["balance"] + transaction.amount

    await database.accounts.update_one(
        {"_id": object_id},
        {"$set": {"balance": new_balance}}
    )

    transaction_data = {
        "account_id": object_id,
        "owner_id": current_user["_id"],
        "type": "deposit",
        "amount": transaction.amount,
        "balance_after": new_balance
    }

    result = await database.transactions.insert_one(
        transaction_data
    )

    return {
        "id": str(result.inserted_id),
        "account_id": account_id,
        "type": "deposit",
        "amount": transaction.amount,
        "balance_after": new_balance
    }
    

@router.post(
    "/{account_id}/withdraw",
    response_model=TransactionResponse
)
async def withdraw(
    account_id: str,
    transaction: TransactionCreate,
    current_user=Depends(get_current_user),
    database=Depends(get_database)
):
    try:
        object_id = ObjectId(account_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

    account = await database.accounts.find_one({
        "_id": object_id,
        "owner_id": current_user["_id"]
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account["status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    if transaction.amount > account["balance"]:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    new_balance = account["balance"] - transaction.amount

    await database.accounts.update_one(
        {"_id": object_id},
        {"$set": {"balance": new_balance}}
    )

    transaction_data = {
        "account_id": object_id,
        "owner_id": current_user["_id"],
        "type": "withdraw",
        "amount": transaction.amount,
        "balance_after": new_balance
    }

    result = await database.transactions.insert_one(
        transaction_data
    )

    return {
        "id": str(result.inserted_id),
        "account_id": account_id,
        "type": "withdraw",
        "amount": transaction.amount,
        "balance_after": new_balance
    }