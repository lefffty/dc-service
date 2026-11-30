from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base
from app.core.constants import ProjectConsts


class Project(Base):
    __tablename__ = "project"

    id =            Column(Integer, primary_key=True, autoincrement=True)
    name =          Column(String(ProjectConsts.NAME_LENGTH), nullable=False)
    created_at =    Column(DateTime, nullable=False, default=func.now())
    updated_at =    Column(DateTime, nullable=True, onupdate=func.now())
    company_id =    Column(ForeignKey("company.id"), nullable=False)

    company = relationship("Company", back_populates="projects")
    calculation_results = relationship("CalculationResult", back_populates="project")
    criterion_evaluations = relationship(
        "ProjectCriterionEvaluation",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    alternative_criteria = relationship(
        "AlternativeCriterion",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    project_alternatives = relationship(
        "ProjectAlternative",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    alternatives = relationship(
        "Alternative",
        secondary="project_alternative",
        back_populates="projects",
        viewonly=True,
    )
