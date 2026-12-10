from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.constants import ProjectConsts
from app.models.base import Base


class Project(Base):
    __tablename__ = "project"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(ProjectConsts.NAME_LENGTH), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    company_id: int = Column(ForeignKey("company.id"), nullable=False)

    company = relationship("Company", back_populates="projects")
    calculation_runs = relationship("CalculationRun", back_populates="project", cascade="all, delete-orphan")
    criterion_evaluations = relationship(
        "ProjectCriterionEvaluation",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    alternative_criteria = relationship(
        "AlternativeCriterion", back_populates="project", cascade="all, delete-orphan"
    )
    project_alternatives = relationship(
        "ProjectAlternative", back_populates="project", cascade="all, delete-orphan"
    )
    alternatives = relationship(
        "Alternative",
        secondary="project_alternative",
        back_populates="projects",
        viewonly=True,
    )
