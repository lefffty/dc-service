from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker, SubFactory

from app.models import AlternativeCriterion

from tests.factories import (
    LinguisticEvaluationFactory,
    AlternativeFactory,
    CriterionFactory,
    ProjectFactory,
)


class AlternativeCriterionFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlternativeCriterion

    evaluation = SubFactory(LinguisticEvaluationFactory)
    alternative = SubFactory(AlternativeFactory)
    criterion = SubFactory(CriterionFactory)
    project = SubFactory(ProjectFactory)
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
