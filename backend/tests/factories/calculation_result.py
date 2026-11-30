from factory import Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from app.models import CalculationResult
from tests.factories.alternative import AlternativeFactory
from tests.factories.project import ProjectFactory


class CalculationResultFactory(SQLAlchemyModelFactory):
    class Meta:
        model = CalculationResult

    cc_score = Faker("pyfloat")
    d_minus = Faker("pyfloat")
    d_plus = Faker("pyfloat")
    rank = Faker("pyint")
    calculated_at = Faker("date_time")
    project = SubFactory(ProjectFactory)
    alternative = SubFactory(AlternativeFactory)
