from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import Criterion, CriterionType
from app.schemas.criterion import CriterionCreate, CriterionUpdate


class CriterionFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Criterion

    name = Faker("name")
    description = Faker("sentence")
    type = CriterionType.COST
    created_at = Faker("date_time")
    updated_at = Faker("date_time")


class CriterionCreateFactory(ModelFactory[CriterionCreate]):
    __model__ = CriterionCreate


class CriterionUpdateFactory(ModelFactory[CriterionUpdate]):
    __model__ = CriterionUpdate

    type = CriterionType.COST.value
