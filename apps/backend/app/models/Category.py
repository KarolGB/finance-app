from sqlalchemy import (
    Column,
    String,
    Uuid,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func,
)
from ..core.database import Base
from uuid import uuid7


class Category(Base):
    __tablename__ = "categories"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid7)
    workspace_id = Column(
        Uuid(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = Column(String(50), nullable=False)
    type = Column(String(20), nullable=False)
    icon = Column(String(50), nullable=True)
    color = Column(String(9), nullable=True)
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    archived_at = Column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint("type in ('income','expense')"),
        UniqueConstraint("workspace_id", "name", "type"),
    )
