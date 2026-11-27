from fastapi import APIRouter
from fastapi import Depends

from app.core.deps import WorkspaceContext
from app.core.deps import dbSession
from app.core.deps import require_role

from .schemas import CreateTransaction
from .schemas import TransactionOut
from .services import create_workspace_transaction

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/", response_model=TransactionOut, status_code=201)
def create_transaction(
    data: CreateTransaction,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("member")),
):
    return create_workspace_transaction(db, ctx, data)
