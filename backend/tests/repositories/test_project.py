from typing import List

from app.repositories.project import ProjectRepository

from tests.factories import (
    ProjectFactory,
    AlternativeCriterionFactory,
    ProjectCriterionEvaluationFactory,
    ProjectAlternativeFactory
)


class TestProjectRepository:
    async def test_get_criterion_weights(
        self, 
        project_repo: ProjectRepository, 
        project: ProjectFactory, 
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory]
    ):
        results = await project_repo.get_criterion_weights(project.id)

        assert len(results) == 3
        assert results[0] == [1.0, 2.0, 3.0]

    async def test_project_alternatives_ids(
        self,
        project_repo: ProjectRepository, 
        project: ProjectFactory,
        project_alternatives: List[ProjectAlternativeFactory] 
    ):
        results = await project_repo.get_project_alternatives_ids(project.id)

        expected_ids = [pa.alternative_id for pa in project_alternatives]

        assert len(results) == 3
        assert sorted(results) == sorted(expected_ids)

    async def test_get_criterion_types(
        self,
        project_repo: ProjectRepository,
        project: ProjectFactory,
        alternative_criterion: List[AlternativeCriterionFactory],
    ):
        results = await project_repo.get_alternative_criterions_types(
            project_id=project.id
        )

        assert len(results) == 3
