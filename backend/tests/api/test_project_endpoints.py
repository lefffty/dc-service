from fastapi import status

from app.models.project import Project
from tests.factories import ProjectCreateFactory, ProjectUpdateFactory


class TestProjectEndpoints:
    async def test_get_projects_success(self, client, company, projects):
        response = await client.get(f"/projects/company/{company.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3

    async def test_get_projects_company_not_found(self, client):
        response = await client.get("/projects/company/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Компании не существует"

    async def test_get_project_success(self, client, project):
        response = await client.get(f"/projects/{project.id}") 
        
        assert response.status_code == status.HTTP_200_OK

    async def test_get_project_not_found(self, client):
        response = await client.get("/projects/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_create_project_success(self, client, company):
        data = ProjectCreateFactory.build(company_id=company.id)
        payload = data.model_dump()
        
        response = await client.post("/projects/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        res_data = response.json()
        assert res_data["name"] == data.name

    async def test_update_project_success(self, client, project, company):
        data = ProjectUpdateFactory.build(name="Обновленный проект", company_id=company.id)
        payload = data.model_dump()
        
        response = await client.patch(f"/projects/{project.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Обновленный проект"

    async def test_update_project_not_found(self, client, company):
        payload = {"name": "Новое имя", "company_id": company.id}
        
        response = await client.patch("/projects/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_update_company_not_found(self, client, project):
        payload = {"name": "Новое имя", "company_id": 9999}
        
        response = await client.patch(f"/projects/{project.id}", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Компании не существует"

    async def test_delete_project_success(self, client, project, db_session):
        response = await client.delete(f"/projects/{project.id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(Project, project.id) is None

    async def test_delete_project_not_found(self, client):
        response = await client.delete("/projects/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"
