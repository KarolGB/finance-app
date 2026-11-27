from fastapi import HTTPException
from sqlalchemy import update, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from app.core.deps import WorkspaceContext
from app.models.Category import Category
from .schemas import CreateCategory, UpdateCategory
from uuid import UUID


def get_workspace_categories(db: Session, ctx: WorkspaceContext):
    return (
        db.query(Category)
        .where(
            Category.workspace_id == ctx.workspace_id, Category.archived_at.is_(None)
        )
        .all()
    )


def create_workspace_category(db: Session, ctx: WorkspaceContext, data: CreateCategory):
    new_category = Category(
        workspace_id=ctx.workspace_id,
        name=data.name,
        type=data.type,
        icon=data.icon,
        color=data.color,
    )
    try:
        db.add(new_category)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Category Already Exists With This Name And Type"
        )
    return get_workspace_categories(db, ctx)


def update_workspace_category(
    db: Session, ctx: WorkspaceContext, category_id: UUID, data: UpdateCategory
):
    stmt = (
        update(Category)
        .where(Category.id == category_id, Category.workspace_id == ctx.workspace_id)
        .values(**data.model_dump(exclude_unset=True))
    )
    db.execute(stmt)
    db.commit()
    return get_workspace_categories(db, ctx)


def delete_workspace_category(db: Session, ctx: WorkspaceContext, category_id: UUID):
    stmt = (
        update(Category)
        .where(Category.id == category_id, Category.workspace_id == ctx.workspace_id)
        .values(archived_at=func.now())
    )
    db.execute(stmt)
    db.commit()
    return get_workspace_categories(db, ctx)
