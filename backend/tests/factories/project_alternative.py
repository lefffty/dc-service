from factory.alchemy import SQLAlchemyModelFactory
from factory import SubFactory

from app.models import ProjectAlternative

from tests.factories import ProjectFactory, AlternativeFactory


class ProjectAlternativeFactory(SQLAlchemyModelFactory):
    class Meta:
        model = ProjectAlternative

    project = SubFactory(ProjectFactory)
    alternative = SubFactory(AlternativeFactory)
