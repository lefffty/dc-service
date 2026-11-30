from sqlalchemy import Column, DateTime, Float, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.constants import AlternativeConsts
from app.models.base import Base


class Alternative(Base):
    __tablename__ = "alternative"

    id =            Column(Integer, primary_key=True, autoincrement=True, comment="Идентификатор локации")
    name =          Column(String(AlternativeConsts.NAME_LENGTH), nullable=False, comment="Название локации")
    city =          Column(String(AlternativeConsts.CITY_LENGTH), nullable=False, comment="Город")
    region =        Column(String(AlternativeConsts.REGION_LENGTH), nullable=False, comment="Регион")
    address =       Column(String(AlternativeConsts.ADDRESS_LENGTH), nullable=False, comment="Адрес")
    latitude =      Column(Float(precision=24), nullable=False, comment="Широта")
    longitude =     Column(Float(precision=24), nullable=False, comment="Долгота")
    created_at =    Column(DateTime, default=func.now(), comment="Дата и время создания")
    updated_at =    Column(DateTime, default=func.now(), onupdate=func.now(), comment="Дата и время последнего обновления данных")

    calculation_results = relationship("CalculationResult", back_populates="alternative")
    alternative_criteria = relationship("AlternativeCriterion", back_populates="alternative")
    projects = relationship(
        "Project",
        secondary="project_alternative",
        back_populates="alternatives",
        viewonly=True,
    )
    project_alternatives = relationship(
        "ProjectAlternative",
        back_populates="alternative"
    )
