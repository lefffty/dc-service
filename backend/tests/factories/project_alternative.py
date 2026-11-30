from factory import SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from app.models import ProjectAlternative
from tests.factories import AlternativeFactory, ProjectFactory


class ProjectAlternativeFactory(SQLAlchemyModelFactory):
    class Meta:
        model = ProjectAlternative

    project = SubFactory(ProjectFactory)
    alternative = SubFactory(AlternativeFactory)
