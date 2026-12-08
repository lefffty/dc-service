import enum

from sqlalchemy import Column, DateTime, Enum, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.core.constants import CriterionConsts
from app.models.base import Base


class CriterionType(enum.Enum):
    BENEFIT = "benefit"
    COST = "cost"


class Criterion(Base):
    __tablename__ = "criterion"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор")
    name = Column(
        String(CriterionConsts.NAME_LENGTH), nullable=False, comment="Название"
    )
    description = Column(
        Text, nullable=True, default="No description", comment="Описание"
    )
    type: str = Column(
        Enum(CriterionType),
        default=CriterionType.COST,
        nullable=False,
        comment="Тип критерия",
    )
    created_at = Column(DateTime, default=func.now(), comment="Дата и время создания")
    updated_at = Column(
        DateTime, onupdate=func.now(), comment="Дата и время последнего обновления"
    )

    criterion_evaluations = relationship(
        "ProjectCriterionEvaluation", back_populates="criterion"
    )
    alternative_criteria = relationship(
        "AlternativeCriterion",
        back_populates="criterion",
    )
