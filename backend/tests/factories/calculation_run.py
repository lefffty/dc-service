from factory import SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from polyfactory.factories.pydantic_factory import ModelFactory

from app.models.calculation_run import CalculationRun, CalculationRunStatus
from app.schemas.calculation_run import CalculationRunCreate

from tests.factories.user import UserFactory
from tests.factories.project import ProjectFactory


class CalculationRunFactory(SQLAlchemyModelFactory):
    class Meta:
        model = CalculationRun

    project = SubFactory(ProjectFactory)
    user = SubFactory(UserFactory)
    status = CalculationRunStatus.COMPLETE.value


class CalculationRunCreateFactory(ModelFactory[CalculationRunCreate]):
    __model__ = CalculationRunCreate
