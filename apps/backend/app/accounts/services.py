from fastapi import HTTPException
from sqlalchemy import or_, func, select, update
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.deps import WorkspaceContext
from .schemas import CreateAccount, UpdateAccount

from app.models.Account import Account
from app.models.Transaction import Transaction
from uuid import UUID


def _sum_by_account(
    db: Session,
    ctx: WorkspaceContext,
    account_column,
    transaction_type: str,
):
    stmt = select(
        account_column,
        func.sum(Transaction.amount),
    )
    stmt = stmt.where(
        Transaction.workspace_id == ctx.workspace_id,
        Transaction.deleted_at.is_(None),
        Transaction.type == transaction_type,
    )
    stmt = stmt.group_by(account_column)
    rows = db.execute(stmt).all()
    totals = {}

    for account_id, total in rows:
        totals[account_id] = int(total)

    return totals


def create_workspace_account(db: Session, ctx: WorkspaceContext, data: CreateAccount):
    new_account = Account(
        workspace_id=ctx.workspace_id, owner_id=ctx.user.id, **data.model_dump()
    )
    try:
        db.add(new_account)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Category Already Exists With This Name And Type"
        )


def get_workspace_accounts(db: Session, ctx: WorkspaceContext):
    incomes = _sum_by_account(db, ctx, Transaction.account_id, "income")
    expenses = _sum_by_account(db, ctx, Transaction.account_id, "expense")
    transfers_out = _sum_by_account(db, ctx, Transaction.account_id, "transfer")
    transfers_in = _sum_by_account(db, ctx, Transaction.to_account_id, "transfer")
    stmt = select(Account)
    stmt = stmt.where(
        Account.workspace_id == ctx.workspace_id,
        Account.archived_at.is_(None),
        or_(
            Account.visibility == "shared",
            Account.owner_id == ctx.user.id,
        ),
    )
    stmt = stmt.order_by(Account.name)

    accounts = db.scalars(stmt).all()
    result = []

    for account in accounts:
        balance = account.initial_balance
        balance = balance + incomes.get(account.id, 0)
        balance = balance - expenses.get(account.id, 0)
        balance = balance - transfers_out.get(account.id, 0)
        balance = balance + transfers_in.get(account.id, 0)

        account_data = {
            "id": account.id,
            "name": account.name,
            "type": account.type,
            "visibility": account.visibility,
            "balance": balance,
        }
        result.append(account_data)

    return result


def update_workspace_account(
    db: Session, ctx: WorkspaceContext, data: UpdateAccount, account_id: UUID
):
    stmt = (
        update(Account)
        .where(Account.id == account_id, Account.workspace_id == ctx.workspace_id)
        .values(**data.model_dump(exclude_unset=True))
    )
    db.execute(stmt)
    db.commit()
    return get_workspace_accounts(db, ctx)


def delete_workspace_account(db: Session, ctx: WorkspaceContext, account_id: UUID):
    stmt = (
        update(Account)
        .where(Account.id == account_id, Account.workspace_id == ctx.workspace_id)
        .values(archived_at=func.now())
    )
    db.execute(stmt)
    db.commit()
    return get_workspace_accounts(db, ctx)
