from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship, validates

from app.core.constants import UserConsts
from app.core.utils import check_email
from app.models.base import Base


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(UserConsts.FIRST_NAME_LENGTH), nullable=False)
    middle_name = Column(String(UserConsts.MIDDLE_NAME_LENGTH), nullable=True)
    last_name = Column(String(UserConsts.LAST_NAME_LENGTH), nullable=False)
    email = Column(String(UserConsts.EMAIL_LENGTH), nullable=False, unique=True)
    password = Column(String(UserConsts.PASSWORD_LENGTH), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now()
    )
    role_id = Column(ForeignKey("role.id"), nullable=False)
    company_id = Column(ForeignKey("company.id"), nullable=False)

    role = relationship("Role", back_populates="users")
    company = relationship("Company", back_populates="users")
    calculation_runs = relationship("CalculationRun", back_populates="user", cascade="all, delete-orphan")

    @validates("email")
    def validate_email(self, _, value: str):
        if not value:
            raise ValueError("Адрес электронной почты не должен быть пустым")
        if len(value) > UserConsts.EMAIL_LENGTH:
            raise ValueError("Адрес электронной почты слишком длинный")
        if not check_email(value):
            raise ValueError("Указанный адрес электронной почты(%s) некорректен", value)
        return value
