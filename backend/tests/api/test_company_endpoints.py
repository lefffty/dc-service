from typing import List
from unittest.mock import patch
from fastapi import status

from app.repositories.company import CompanyRepository

from tests.factories import CompanyCreateFactory, CompanyUpdateFactory, ProjectFactory


class TestCompanyEndpoints:
    
    async def test_get_companies_success(self, client, companies):
        response = await client.get("/company/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert data[0]["name"] is not None
        assert set(data[0]) == {"id", "name"}

    async def test_get_company_success(self, client, company, projects: List[ProjectFactory]):
        response = await client.get(f"/company/{company.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == company.id
        assert data["name"] == company.name
        assert len(data["projects"]) == len(projects)

    async def test_get_company_not_found(self, client):
        response = await client.get("/company/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_create_company_success(self, client):
        data = CompanyCreateFactory.build()
        payload = {"name": data.name}
        
        response = await client.post("/company/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["name"] == data.name

    async def test_create_company_conflict(self, client, company):
        payload = {"name": company.name}
        
        response = await client.post("/company/", json=payload)
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Компания с таким названием уже существует"

    async def test_update_company_success(self, client, company):
        data = CompanyUpdateFactory.build(name="Updated Company Name")
        payload = {"name": data.name}
        
        response = await client.patch(f"/company/{company.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Updated Company Name"

    async def test_update_company_not_found(self, client):
        payload = {"name": "New Name"}
        response = await client.patch("/company/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_delete_company_success(self, client, company, db_session):
        with patch.object(CompanyRepository, "has_projects", return_value=False), \
             patch.object(CompanyRepository, "has_users", return_value=False):
            
            response = await client.delete(f"/company/{company.id}")
            
            assert response.status_code == status.HTTP_204_NO_CONTENT
            from app.models.company import Company
            assert await db_session.get(Company, company.id) is None

    async def test_delete_company_not_found(self, client):
        response = await client.delete("/company/9999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_delete_company_has_projects(self, client, company):
        with patch.object(CompanyRepository, "has_projects", return_value=True), \
             patch.object(CompanyRepository, "has_users", return_value=False):
            
            response = await client.delete(f"/company/{company.id}")
            
            assert response.status_code == status.HTTP_409_CONFLICT
            assert response.json()["detail"] == "Нельзя удалить компанию, для которой назначены проекты"

    async def test_delete_company_has_users(self, client, company):
        with patch.object(CompanyRepository, "has_projects", return_value=False), \
             patch.object(CompanyRepository, "has_users", return_value=True):
            
            response = await client.delete(f"/company/{company.id}")
            
            assert response.status_code == status.HTTP_409_CONFLICT
            assert response.json()["detail"] == "Нельзя удалить компанию, для которой назначены пользователи"
