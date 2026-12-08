from sqlalchemy import (Column, DateTime, Float, ForeignKey, Integer,
                        SmallInteger, func)
from sqlalchemy.orm import relationship

from app.models.base import Base


class CalculationResult(Base):
    __tablename__ = "calculation_result"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор")
    cc_score = Column(Float, nullable=False, comment="Коэффициент близости")
    d_minus = Column(
        Float, nullable=False, comment="Расстояние до негативного идеального решения"
    )
    d_plus = Column(
        Float, nullable=False, comment="Расстояние до позитивного идеального решения"
    )
    rank = Column(SmallInteger, nullable=False, comment="Ранг альтернативы")
    calculated_at = Column(
        DateTime, default=func.now(), comment="Дата и время получения результата"
    )

    project_id: int = Column(
        ForeignKey("project.id"), nullable=False, comment="Ссылка на проект"
    )
    alternative_id: int = Column(
        ForeignKey("alternative.id"), nullable=False, comment="Ссылка на альтернативы"
    )

    project = relationship("Project", back_populates="calculation_results")
    alternative = relationship("Alternative", back_populates="calculation_results")
