from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import Company
from app.schemas.company import CompanyCreate, CompanyUpdate


class CompanyFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Company

    name = Faker("name")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")


class CompanyCreateFactory(ModelFactory[CompanyCreate]):
    __model__ = CompanyCreate


class CompanyUpdateFactory(ModelFactory[CompanyUpdate]):
    __model__ = CompanyUpdate
