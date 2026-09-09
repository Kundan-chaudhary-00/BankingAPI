from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId

from app.database.connection import get_database
from app.dependencies.auth import get_current_user
from app.schemas.transfer import (
    TransferCreate,
    TransferResponse
)


router = APIRouter(
    prefix="/transfers",
    tags=["Transfers"]
)

@router.post("/", response_model=TransferResponse)
async def transfer_money(
    transfer: TransferCreate,
    current_user=Depends(get_current_user),
    database=Depends(get_database)
):
    try:
        from_id = ObjectId(transfer.from_account_id)
        to_id = ObjectId(transfer.to_account_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

    if from_id == to_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot transfer to the same account"
        )

    from_account = await database.accounts.find_one({
        "_id": from_id,
        "owner_id": current_user["_id"]
    })

    if not from_account:
        raise HTTPException(
            status_code=404,
            detail="Source account not found"
        )

    to_account = await database.accounts.find_one({
        "_id": to_id
    })

    if not to_account:
        raise HTTPException(
            status_code=404,
            detail="Destination account not found"
        )

    if from_account["status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Source account is not active"
        )

    if to_account["status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Destination account is not active"
        )

    if transfer.amount > from_account["balance"]:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    new_from_balance = (
        from_account["balance"] - transfer.amount
    )

    new_to_balance = (
        to_account["balance"] + transfer.amount
    )

    await database.accounts.update_one(
        {"_id": from_id},
        {"$set": {"balance": new_from_balance}}
    )

    await database.accounts.update_one(
        {"_id": to_id},
        {"$set": {"balance": new_to_balance}}
    )

    await database.transactions.insert_one({
        "account_id": from_id,
        "owner_id": current_user["_id"],
        "type": "transfer_out",
        "amount": transfer.amount,
        "balance_after": new_from_balance,
        "related_account_id": to_id
    })

    await database.transactions.insert_one({
        "account_id": to_id,
        "owner_id": to_account["owner_id"],
        "type": "transfer_in",
        "amount": transfer.amount,
        "balance_after": new_to_balance,
        "related_account_id": from_id
    })

    return {
        "message": "Transfer successful",
        "amount": transfer.amount,
        "from_account_id": transfer.from_account_id,
        "to_account_id": transfer.to_account_id
    }