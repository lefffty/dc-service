from sqlalchemy import Column, Float, ForeignKey, Integer, SmallInteger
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

    alternative_id: int = Column(
        ForeignKey("alternative.id"), nullable=False, comment="Ссылка на альтернативы"
    )
    run_id: int = Column(
        ForeignKey("calculation_run.id"), nullable=False, comment="Ссылка на прогона",
    )

    alternative = relationship("Alternative", back_populates="calculation_results")
    run = relationship("CalculationRun", back_populates="calculation_results")
