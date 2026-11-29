from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from app.models import Company


class CompanyFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Company

    name = Faker("name")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
