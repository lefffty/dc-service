from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory
from polyfactory.factories.pydantic_factory import ModelFactory

from app.models import LinguisticEvaluation
from app.schemas.linguistic_evaluation import LinguisticEvaluationUpdate, LinguisticEvaluationCreate


class LinguisticEvaluationFactory(SQLAlchemyModelFactory):
    class Meta:
        model = LinguisticEvaluation

    name = Faker("name")
    lower_value = 1.0
    median_value = 2.0
    upper_value = 3.0
    created_at = Faker("date_time")
    updated_at = Faker("date_time")


class LinguisticEvaluationCreateFactory(ModelFactory[LinguisticEvaluationCreate]):
    __model__ = LinguisticEvaluationCreate

    lower_value = 1.0
    median_value = 5.0
    upper_value = 9.0


class LinguisticEvaluationUpdateFactory(ModelFactory[LinguisticEvaluationUpdate]):
    __model__ = LinguisticEvaluationUpdate

    name = "Evaluation name"
    lower_value = 1.0
    median_value = 5.0
    upper_value = 9.0
