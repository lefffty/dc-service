from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker, SubFactory

from app.models import Project

from tests.factories.company import CompanyFactory


class ProjectFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Project

    name = Faker("name")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
    company = SubFactory(CompanyFactory)
