from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory

from app.models import Alternative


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
