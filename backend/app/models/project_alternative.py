from sqlalchemy import Column, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base


class ProjectAlternative(Base):
    __tablename__ = "project_alternative"

    project_id: int = Column(
        ForeignKey("project.id"), nullable=False, comment="Ссылка на проект"
    )
    alternative_id: int = Column(
        ForeignKey("alternative.id"), nullable=False, comment="Ссылка на альтернативу"
    )

    project = relationship("Project", back_populates="project_alternatives")
    alternative = relationship("Alternative", back_populates="project_alternatives")

    __table_args__ = (
        PrimaryKeyConstraint(
            "project_id", "alternative_id", name="pk_project_alternative"
        ),
    )
