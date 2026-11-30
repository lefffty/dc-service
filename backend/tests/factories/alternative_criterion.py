from factory import Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from app.models import AlternativeCriterion

from tests.factories.alternative import AlternativeFactory
from tests.factories.criterion import CriterionFactory
from tests.factories.linguistic_evaluation import LinguisticEvaluationFactory
from tests.factories.project import ProjectFactory


class AlternativeCriterionFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlternativeCriterion

    evaluation = SubFactory(LinguisticEvaluationFactory)
    alternative = SubFactory(AlternativeFactory)
    criterion = SubFactory(CriterionFactory)
    project = SubFactory(ProjectFactory)
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
