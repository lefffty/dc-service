from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from app.models import LinguisticEvaluation


class LinguisticEvaluationFactory(SQLAlchemyModelFactory):
    class Meta:
        model = LinguisticEvaluation

    name = Faker("name")
    lower_value = Faker("pyfloat")
    median_value = Faker("pyfloat")
    upper_value = Faker("pyfloat")
    created_at = Faker("date_time")
    updated_at = None
