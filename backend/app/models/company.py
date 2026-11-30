from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.orm import relationship
from sqlalchemy.types import Integer

from app.core.constants import CompanyConsts
from app.models.base import Base


class Company(Base):
    __tablename__ = "company"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(CompanyConsts.NAME_LENGTH), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now()
    )

    projects = relationship("Project", back_populates="company")
    users = relationship("User", back_populates="company")
