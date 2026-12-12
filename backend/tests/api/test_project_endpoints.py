from unittest.mock import patch
from httpx import AsyncClient
from fastapi import status

from app.models.project import Project
from app.models.project_alternative import ProjectAlternative
from tests.factories import ProjectCreateFactory, ProjectUpdateFactory, AlternativeFactory


class TestProjectEndpoints:
    async def test_get_projects_success(self, client: AsyncClient, company, projects):
        response = await client.get(f"/projects/company/{company.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert data[0]["created_at"]

    async def test_get_projects_company_not_found(self, client):
        response = await client.get("/projects/company/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Компании не существует"

    async def test_get_project_success(self, client: AsyncClient, project):
        response = await client.get(f"/projects/{project.id}") 
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["created_at"]

    async def test_get_project_not_found(self, client):
        response = await client.get("/projects/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_create_project_success(self, client: AsyncClient, company):
        data = ProjectCreateFactory.build(company_id=company.id)
        payload = data.model_dump()
        
        response = await client.post("/projects/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        res_data = response.json()
        assert res_data["name"] == data.name

    async def test_update_project_success(self, client: AsyncClient, project, company):
        data = ProjectUpdateFactory.build(name="Обновленный проект", company_id=company.id)
        payload = data.model_dump()
        
        response = await client.patch(f"/projects/{project.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Обновленный проект"

    async def test_update_project_not_found(self, client: AsyncClient, company):
        payload = {"name": "Новое имя", "company_id": company.id}
        
        response = await client.patch("/projects/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_update_company_not_found(self, client: AsyncClient, project):
        payload = {"name": "Новое имя", "company_id": 9999}
        
        response = await client.patch(f"/projects/{project.id}", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Компании не существует"

    async def test_delete_project_success(self, client: AsyncClient, project, db_session):
        response = await client.delete(f"/projects/{project.id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(Project, project.id) is None

    async def test_delete_project_not_found(self, client):
        response = await client.delete("/projects/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"


    async def test_add_alternative_success(self, client: AsyncClient, project, db_session):
        alternative = AlternativeFactory()
        db_session.add(alternative)
        await db_session.commit()

        response = await client.post(f"/projects/{project.id}/alternatives/{alternative.id}/add")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["project_id"] == project.id
        assert response.json()["alternative_id"] == alternative.id

    async def test_add_alternative_project_not_found(self, client: AsyncClient, alternatives):
        response = await client.post(f"/projects/9999/alternatives/{alternatives[0].id}/add")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_add_alternative_alternative_not_found(self, client: AsyncClient, project):
        response = await client.post(f"/projects/{project.id}/alternatives/9999/add")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Альтернативы не существует"

    async def test_add_alternative_conflict(self, client: AsyncClient, project, alternatives, project_alternatives):
        existing_alt = alternatives[0]
        
        response = await client.post(f"/projects/{project.id}/alternatives/{existing_alt.id}/add")
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Альтернатива уже добавлена"

    async def test_get_alternatives_success(self, client: AsyncClient, project, project_alternatives):
        response = await client.get(f"/projects/{project.id}/alternatives")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert "name" in data[0]

    async def test_get_alternatives_project_not_found(self, client):
        response = await client.get("/projects/9999/alternatives")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_remove_alternative_success(self, client: AsyncClient, project, alternatives, project_alternatives, db_session):
        target_alt = alternatives[0]
        
        response = await client.delete(f"/projects/{project.id}/alternatives/{target_alt.id}/remove")
        
        assert response.status_code == status.HTTP_200_OK, response.json()
        assert response.json() is True
        
        assert await db_session.get(ProjectAlternative, (project.id, target_alt.id)) is None

    async def test_remove_alternative_project_not_found(self, client: AsyncClient, alternatives):
        response = await client.delete(f"/projects/9999/alternatives/{alternatives[0].id}/remove")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_remove_alternative_alternative_not_found(self, client: AsyncClient, project):
        response = await client.delete(f"/projects/{project.id}/alternatives/9999/remove")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Альтернативы не существует"

    async def test_remove_alternative_link_not_found(self, client: AsyncClient, project, db_session):
        alt = AlternativeFactory()
        db_session.add(alt)
        await db_session.commit()
        
        response = await client.delete(f"/projects/{project.id}/alternatives/{alt.id}/remove")
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Такой связки не существует"

    @patch("app.repositories.project.ProjectRepository.get_criterion_weights")
    async def test_get_criterion_weights_success(self, mock_get_weights, client: AsyncClient, project):
        mock_get_weights.return_value = [{"criterion_id": 1, "weight": 0.5}]
        
        response = await client.get(f"/projects/{project.id}/criterions/weights")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [{"criterion_id": 1, "weight": 0.5}]
        mock_get_weights.assert_called_once()

    async def test_get_criterion_weights_project_not_found(self, client):
        response = await client.get("/projects/9999/criterions/weights")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_get_project_settings(self, client, project, criterions, project_criterion_evaluations):
        response = await client.get(f"/projects/{project.id}/settings")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == len(criterions)
        assert data[0]["criterion_id"] == criterions[0].id
        assert data[0]["weight_id"] is not None
        assert data[0]["criterion_type"] in {"cost", "benefit"}

    async def test_get_project_settings_not_found(self, client):
        response = await client.get("/projects/9999/settings")

        assert response.status_code == status.HTTP_404_NOT_FOUND
