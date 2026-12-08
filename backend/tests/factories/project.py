from factory import Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import Project
from app.schemas.project import ProjectCreate, ProjectUpdate

from tests.factories.company import CompanyFactory


class ProjectFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Project

    name = Faker("name")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
    company = SubFactory(CompanyFactory)


class ProjectCreateFactory(ModelFactory[ProjectCreate]):
    __model__ = ProjectCreate


class ProjectUpdateFactory(ModelFactory[ProjectUpdate]):
    __model__ = ProjectUpdate
