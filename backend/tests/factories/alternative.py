from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import Alternative
from app.schemas.alternative import AlternativeCreate, AlternativeUpdate


class AlternativeFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Alternative

    name = Faker("name")
    city = Faker("city")
    region = Faker("state")
    address = Faker("address")
    latitude = Faker("latitude")
    longitude = Faker("longitude")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")


class AlternativeCreateFactory(ModelFactory[AlternativeCreate]):
    __model__ = AlternativeCreate


class AlternativeUpdateFactory(ModelFactory[AlternativeUpdate]):
    __model__ = AlternativeUpdate
