from typing import List
from unittest.mock import patch, AsyncMock

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.project import ProjectRepository
from app.models.project import Project
from app.schemas.project import ProjectUpdate

from tests.factories import (
    ProjectFactory,
    CompanyFactory,
    ProjectCreateFactory,
    ProjectUpdateFactory,
    AlternativeCriterionFactory,
    ProjectCriterionEvaluationFactory,
    ProjectAlternativeFactory
)


class TestProjectRepository:
    async def test_count(
        self, 
        project_repo: ProjectRepository, 
        projects: List[ProjectFactory]
    ):
        result = await project_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        project_repo: ProjectRepository, 
        projects: List[Project]
    ):
        project_id = projects[0].id
        instance = await project_repo.get_by_id(project_id)
        assert instance
        assert instance.id == project_id

    async def test_get_by_id_returns_none(self, project_repo: ProjectRepository):
        project_id = 9999
        instance = await project_repo.get_by_id(project_id)
        assert not instance 

    async def test_create(self, project_repo: ProjectRepository, company: CompanyFactory):
        company_id = company.id
        data = ProjectCreateFactory.build(company_id=company_id)
        project = await project_repo.create(data)
        
        assert project
        assert await project_repo.count() == 1
        assert project.name == data.name

    async def test_update(
        self,
        project_repo: ProjectRepository,
        projects: List[ProjectFactory]
    ):
        project_id = projects[0].id
        data = ProjectUpdateFactory.build(name="Новое имя проекта", company_id=projects[0].company.id)
        
        updated_project = await project_repo.update(project_id, data)
        
        assert updated_project
        assert updated_project.id == project_id
        assert updated_project.name == "Новое имя проекта"

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        project_repo: ProjectRepository, 
        projects: List[ProjectFactory]
    ):
        project_id = projects[0].id
        data = ProjectUpdate()

        with patch.object(
            project_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await project_repo.update(project_id, data)
            
        mock_get_by_id.assert_called_once_with(project_id)
        assert not result

    async def test_delete_returns_true_if_project_exists(
        self, 
        project_repo: ProjectRepository, 
        projects: List[ProjectFactory],
    ):
        project_id = projects[0].id

        result = await project_repo.delete(project_id)
        
        assert result
        assert not await project_repo.get_by_id(project_id)

    async def test_delete_returns_false_if_project_does_not_exist(
        self,
        project_repo: ProjectRepository
    ):
        project_id = 9999

        result = await project_repo.delete(project_id)
        
        assert not result

    async def test_list(
        self,
        project_repo: ProjectRepository,
        projects: List[ProjectFactory]
    ):
        result = await project_repo.list(limit=10, offset=0)

        assert len(result) == 3

    async def test_company_list(
        self,
        project_repo: ProjectRepository,
        db_session: AsyncSession
    ):
        company_1 = CompanyFactory()
        company_2 = CompanyFactory()
        db_session.add_all([company_1, company_2])
        await db_session.flush()

        proj_s = []
        for _ in range(3):
            proj_s.append(ProjectFactory(company=company_1))
            
        proj_s.append(ProjectFactory(company=company_2))
        db_session.add_all(proj_s)
        await db_session.commit()

        result_1 = await project_repo.company_list(company_id=company_1.id)
        assert len(result_1) == 3

        result_2 = await project_repo.company_list(company_id=company_2.id)
        assert len(result_2) == 1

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
