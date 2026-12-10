import enum

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, func, Enum
from sqlalchemy.orm import relationship

from app.models.base import Base


class CalculationRunStatus(enum.Enum):
    PENDING = "pending"
    COMPLETE = "complete"
    FAILED = "failed"


class CalculationRun(Base):
    __tablename__ = "calculation_run"

    id: int = Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор прогона")

    project_id: int = Column(ForeignKey("project.id"), nullable=False, comment="Ссылка на проект")

    user_id: int = Column(ForeignKey("user.id"), nullable=False, comment="Ссылка на пользователя")

    created_at: datetime = Column(DateTime, default=func.now(), server_default=func.now(), nullable=False, comment="Время создания прогона")

    status: CalculationRunStatus = Column(
        Enum(
            CalculationRunStatus, 
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=CalculationRunStatus.PENDING.value,
        server_default=CalculationRunStatus.PENDING.value,
        nullable=False,
        comment="Статус прогона",
    )

    project = relationship("Project", back_populates="calculation_runs")
    user = relationship("User", back_populates="calculation_runs")
    calculation_results = relationship("CalculationResult", back_populates="run", cascade="all, delete-orphan")
