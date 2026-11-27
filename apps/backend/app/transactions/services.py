from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.deps import WorkspaceContext
from app.models.Account import Account
from app.models.Category import Category
from app.models.Transaction import Transaction

from .schemas import CreateTransaction


def _get_usable_account(db: Session, ctx: WorkspaceContext, account_id: UUID):
    stmt = select(Account)
    stmt = stmt.where(
        Account.id == account_id,
        Account.workspace_id == ctx.workspace_id,
        Account.archived_at.is_(None),
        or_(
            Account.visibility == "shared",
            Account.owner_id == ctx.user.id,
        ),
    )

    account = db.scalar(stmt)

    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    return account


def _get_usable_category(
    db: Session,
    ctx: WorkspaceContext,
    category_id: UUID,
    transaction_type: str,
):
    stmt = select(Category)
    stmt = stmt.where(
        Category.id == category_id,
        Category.workspace_id == ctx.workspace_id,
        Category.archived_at.is_(None),
    )

    category = db.scalar(stmt)

    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    if category.type != transaction_type:
        raise HTTPException(
            status_code=400,
            detail="Category type doesn't match the transaction type",
        )

    return category


def create_workspace_transaction(
    db: Session,
    ctx: WorkspaceContext,
    data: CreateTransaction,
):
    _get_usable_account(db, ctx, data.account_id)

    if data.to_account_id is not None:
        _get_usable_account(db, ctx, data.to_account_id)

    if data.category_id is not None:
        _get_usable_category(db, ctx, data.category_id, data.type)

    new_transaction = Transaction(
        workspace_id=ctx.workspace_id,
        created_by=ctx.user.id,
        type=data.type,
        amount=data.amount,
        account_id=data.account_id,
        to_account_id=data.to_account_id,
        category_id=data.category_id,
        title=data.title,
        notes=data.notes,
    )

    if data.occurred_at is not None:
        new_transaction.occurred_at = data.occurred_at

    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Invalid transaction data")
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create transaction")

    return new_transaction
