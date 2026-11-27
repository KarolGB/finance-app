from fastapi import APIRouter, Depends
from app.core.deps import require_role, dbSession, workspaceDep, WorkspaceContext
from .schemas import CategoriesOut, CreateCategory, UpdateCategory
from .services import (
    get_workspace_categories,
    create_workspace_category,
    delete_workspace_category,
    update_workspace_category,
)
from uuid import UUID

router = APIRouter(prefix="/category", tags=["categories"])


@router.get("/", response_model=list[CategoriesOut])
def get_categories(db: dbSession, ctx: workspaceDep):
    return get_workspace_categories(db, ctx)


@router.post("/", response_model=list[CategoriesOut])
def create_category(
    data: CreateCategory,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return create_workspace_category(db, ctx, data)


@router.put("/{category_id}", response_model=list[CategoriesOut])
def update_category(
    data: UpdateCategory,
    category_id: UUID,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return update_workspace_category(db, ctx, category_id, data)


@router.delete("/{category_id}", response_model=list[CategoriesOut])
def delete_category(
    category_id: UUID,
    db: dbSession,
    ctx: WorkspaceContext = Depends(require_role("admin")),
):
    return delete_workspace_category(db, ctx, category_id)
