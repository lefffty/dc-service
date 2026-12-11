from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.constants import RoleConsts
from app.models.base import Base


class Role(Base):
    __tablename__ = "role"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(RoleConsts.NAME_LENGTH), nullable=False, unique=True)
    slug = Column(String(RoleConsts.SLUG_LENGTH), nullable=False, unique=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now()
    )

    users = relationship("User", back_populates="role")
