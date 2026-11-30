from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory

from app.models import LinguisticEvaluation


class LinguisticEvaluationFactory(SQLAlchemyModelFactory):
    class Meta:
        model = LinguisticEvaluation

    name = Faker("name")
    lower_value = 1.0
    median_value = 2.0
    upper_value = 3.0
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
