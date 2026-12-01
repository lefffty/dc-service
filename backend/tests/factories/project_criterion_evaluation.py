from factory import Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from app.models import ProjectCriterionEvaluation
from tests.factories import (CriterionFactory, LinguisticEvaluationFactory,
                             ProjectFactory)


class ProjectCriterionEvaluationFactory(SQLAlchemyModelFactory):
    class Meta:
        model = ProjectCriterionEvaluation

    project = SubFactory(ProjectFactory)
    criterion = SubFactory(CriterionFactory)
    evaluation = SubFactory(LinguisticEvaluationFactory)
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
