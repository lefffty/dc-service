from sqlalchemy import Column, DateTime, Enum, ForeignKey, PrimaryKeyConstraint, func
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.models.criterion import CriterionType


class ProjectCriterionEvaluation(Base):
    __tablename__ = "project_criterion_evaluation"

    project_id: int = Column(
        ForeignKey("project.id"), nullable=False, comment="Ссылка на проект"
    )
    criterion_id: int = Column(
        ForeignKey("criterion.id"), nullable=False, comment="Ссылка на критерий"
    )
    evaluation_id: int = Column(
        ForeignKey("linguistic_evaluation.id"),
        nullable=False,
        comment="Ссылка на оценку",
    )
    created_at = Column(
        DateTime, default=func.now(), comment="Дата и время создания записи"
    )
    updated_at = Column(
        DateTime, onupdate=func.now(), comment="Дата и время обновления записи"
    )

    project = relationship("Project", back_populates="criterion_evaluations")
    criterion = relationship("Criterion", back_populates="criterion_evaluations")
    evaluation = relationship(
        "LinguisticEvaluation", back_populates="criterion_evaluations"
    )

    __table_args__ = (
        PrimaryKeyConstraint(
            "project_id", "criterion_id", name="pk_project_criterion_evaluation"
        ),
    )
