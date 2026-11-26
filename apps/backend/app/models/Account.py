from sqlalchemy import (
    Column,
    String,
    Uuid,
    DateTime,
    func,
    ForeignKey,
    CheckConstraint,
    BigInteger,
)
from ..core.database import Base
from uuid import uuid7


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid7)
    workspace_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    owner_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        index=True,
    )
    name = Column(String(50), nullable=False)
    type = Column(String(20), nullable=False, default="bank", server_default="bank")
    initial_balance = Column(BigInteger, default=0, nullable=False, server_default="0")
    visibility = Column(
        String(10), nullable=False, default="shared", server_default="shared"
    )
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    archived_at = Column(DateTime(timezone=True))
    __table_args__ = (
        CheckConstraint("type in ('cash','bank','savings','investments')"),
        CheckConstraint("visibility in ('shared','private')"),
    )
