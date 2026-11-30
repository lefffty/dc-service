from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from app.models import Criterion, CriterionType


class CriterionFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Criterion

    name =          Faker("name")
    description =   Faker("sentence")
    type =          CriterionType.COST
    created_at =    Faker("date_time")
    updated_at =    None
