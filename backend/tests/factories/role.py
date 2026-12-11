from factory import Faker, Sequence
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import Role
from app.schemas.role import RoleCreate, RoleUpdate


class RoleFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Role

    name = Faker("name")
    slug = Sequence(lambda index: f"role-{index}")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")


class RoleCreateFactory(ModelFactory[RoleCreate]):
    __model__ = RoleCreate


class RoleUpdateFactory(ModelFactory[RoleUpdate]):
    __model__ = RoleUpdate
