from sqlalchemy import Column, String, Text, DateTime, Integer, Enum, func
from sqlalchemy.orm import relationship

import enum

from app.models.base import Base
from app.core.constants import CriterionConsts


class CriterionType(enum.Enum):
    BENEFIT =   "benefit"
    COST =      "cost"


class Criterion(Base):
    __tablename__ = "criterion"

    id =            Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор")
    name =          Column(String(CriterionConsts.NAME_LENGTH), nullable=False, comment="Название")
    description =   Column(Text, nullable=True, default="No description", comment="Описание")
    type =          Column(Enum(CriterionType), default=CriterionType.COST, nullable=False, comment="Тип критерия")
    created_at =    Column(DateTime, default=func.now(), comment="Дата и время создания")
    updated_at =    Column(DateTime, onupdate=func.now(), comment="Дата и время последнего обновления")

    criterion_evaluations = relationship(
        "ProjectCriterionEvaluation",
        back_populates="criterion"
    )
    alternative_criteria = relationship(
        "AlternativeCriterion",
        back_populates="criterion",
    )

