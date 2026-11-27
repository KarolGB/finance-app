from fastapi import Depends, HTTPException, Header
from dataclasses import dataclass
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from typing import Annotated
from sqlalchemy.orm import Session
from .database import get_db
from app.users.schema import UserSchema
from app.models.User import User
from app.models.WorkspaceMember import WorkspaceMember
from .config import settings
from uuid import UUID

bearer_schema = HTTPBearer(auto_error=False)
dbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: dbSession,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_schema),
):
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or missing authentication token",
    )
    if credentials is None:
        raise unauthorized
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=settings.jwt_algorithm
        )
        raw_sub = payload.get("sub")
        if not raw_sub:
            raise unauthorized
        user_id = UUID(raw_sub)
    except:
        raise unauthorized

    user = db.query(User).where(User.id == user_id).first()
    if user is None:
        raise unauthorized
    return user


userDep = Annotated[User, Depends(get_current_user)]


@dataclass(frozen=True, slots=True)
class WorkspaceContext:
    workspace_id: UUID
    user: User
    role: str


def get_workspace_ctx(
    db: dbSession, user: userDep, x_workspace_id: UUID = Header(alias="X-Worspace-Id")
):
    role = (
        db.query(WorkspaceMember.role)
        .where(
            WorkspaceMember.workspace_id == x_workspace_id,
            WorkspaceMember.user_id == user.id,
        )
        .scalar()
    )
    if role is None:
        raise HTTPException(status_code=403, detail="Not A Member Of This Workspace")

    return WorkspaceContext(workspace_id=x_workspace_id, role=role, user=user)


workspaceDep = Annotated[WorkspaceContext, Depends(get_workspace_ctx)]

ROLE_RANK = {"viewer": 0, "member": 1, "admin": 2, "owner": 3}


def require_role(min_role: str):
    def checker(ctx: workspaceDep) -> WorkspaceContext:
        if ROLE_RANK[ctx.role] < ROLE_RANK[min_role]:
            raise HTTPException(status_code=403, detail="Insufficient Permissions")
        return ctx

    return checker
