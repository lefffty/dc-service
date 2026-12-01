from sqlalchemy import (CheckConstraint, Column, DateTime, Float, Integer,
                        String, func)
from sqlalchemy.orm import relationship

from app.core.constants import LinguisticEvaluationConsts
from app.models.base import Base


class LinguisticEvaluation(Base):
    __tablename__ = "linguistic_evaluation"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор")
    name = Column(
        String(LinguisticEvaluationConsts.NAME_LENGTH),
        nullable=False,
        comment="Название",
    )
    lower_value = Column(Float, nullable=False, comment="Нижняя граница оценки")
    median_value = Column(Float, nullable=False, comment="Наиболее вероятное значение")
    upper_value = Column(Float, nullable=False, comment="Верхняя граница оценки")
    created_at = Column(DateTime, default=func.now(), comment="Дата создания записи")
    updated_at = Column(
        DateTime, onupdate=func.now(), comment="Дата последнего обновления записи"
    )

    criterion_evaluations = relationship(
        "ProjectCriterionEvaluation", back_populates="evaluation"
    )
    alternative_criteria = relationship(
        "AlternativeCriterion",
        back_populates="evaluation",
    )

    __table_args__ = (
        CheckConstraint(
            "lower_value <= median_value AND median_value <= upper_value",
            name="chk_linguistic_evaluation_ordering",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="chk_linguistic_evaluation_name_not_blank",
        ),
    )
