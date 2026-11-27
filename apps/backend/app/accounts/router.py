from fastapi import APIRouter, Depends
from app.core.deps import require_role, dbSession, WorkspaceContext, workspaceDep
from .schemas import CreateAccount, UpdateAccount
from .services import (
    get_workspace_accounts,
    create_workspace_account,
    update_workspace_account,
    delete_workspace_account,
)
from uuid import UUID

router = APIRouter(prefix="/account", tags=["accounts"])


@router.post("/")
def create_account(
    data: CreateAccount,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return create_workspace_account(db, ctx, data)


@router.get("/")
def get_accounts(db: dbSession, ctx: workspaceDep):
    return get_workspace_accounts(db, ctx)


@router.put("/{account_id}")
def update_account(
    account_id: UUID,
    data: UpdateAccount,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return update_workspace_account(db, ctx, data, account_id)


@router.delete("/{account_id}")
def delete_account(
    account_id: UUID,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return delete_workspace_account(db, ctx, account_id)
