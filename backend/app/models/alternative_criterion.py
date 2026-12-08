from sqlalchemy import Column, DateTime, ForeignKey, PrimaryKeyConstraint, func
from sqlalchemy.orm import relationship

from app.models.base import Base


class AlternativeCriterion(Base):
    __tablename__ = "alternative_criterion"

    alternative_id: int = Column(
        ForeignKey("alternative.id", ondelete="CASCADE"),
        nullable=False,
        comment="Ссылка на альтернативу (локацию)",
    )
    criterion_id: int = Column(
        ForeignKey("criterion.id", ondelete="CASCADE"),
        nullable=False,
        comment="Ссылка на критерий",
    )
    evaluation_id: int = Column(
        ForeignKey("linguistic_evaluation.id"),
        nullable=False,
        comment="Ссылка на лингвистическую оценку",
    )
    project_id: int = Column(
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        comment="Ссылка на проект",
    )
    created_at = Column(
        DateTime,
        default=func.now(),
        nullable=False,
        comment="Дата и время создания записи",
    )
    updated_at = Column(
        DateTime,
        onupdate=func.now(),
        nullable=False,
        comment="Дата и время обновления записи",
    )

    alternative = relationship("Alternative", back_populates="alternative_criteria")
    criterion = relationship("Criterion", back_populates="alternative_criteria")
    evaluation = relationship(
        "LinguisticEvaluation", back_populates="alternative_criteria"
    )
    project = relationship("Project", back_populates="alternative_criteria")

    __table_args__ = (
        PrimaryKeyConstraint(
            "alternative_id",
            "criterion_id",
            "project_id",
            name="pk_alternative_criterion",
        ),
    )
