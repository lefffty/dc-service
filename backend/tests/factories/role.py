from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory

from app.models import Role


class RoleFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Role

    name = Faker("name")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
