from fastapi import status

from app.models.criterion import Criterion
from tests.factories import CriterionCreateFactory, CriterionUpdateFactory


class TestCriterionEndpoints:

    async def test_create_criterion_success(self, client):
        data = CriterionCreateFactory.build()
        payload = data.model_dump(mode="json")
        
        response = await client.post("/criterions/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        
        res_data = response.json()
        assert res_data["name"] == data.name
        assert res_data["type"] == data.type.value if hasattr(data.type, 'value') else data.type
        assert "id" in res_data

    async def test_update_criterion_success(self, client, criterions):
        criterion = criterions[0]
        data = CriterionUpdateFactory.build(name="Обновленный критерий")
        payload = data.model_dump(mode="json")
        
        response = await client.patch(f"/criterions/{criterion.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Обновленный критерий"

    async def test_update_criterion_not_found(self, client):
        data = CriterionUpdateFactory.build()
        payload = data.model_dump(mode="json")
        
        response = await client.patch("/criterions/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Критерия не существует"

    async def test_delete_criterion_success(self, client, criterions, db_session):
        criterion = criterions[0]
        
        response = await client.delete(f"/criterions/{criterion.id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(Criterion, criterion.id) is None

    async def test_delete_criterion_not_found(self, client):
        response = await client.delete("/criterions/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Критерия не существует"

    async def test_get_criterions_success(self, client, criterions):
        response = await client.get("/criterions/")
        
        assert response.status_code == status.HTTP_200_OK, response.json()
        data = response.json()
        
        assert len(data) == 3
        assert "name" in data[0]
        assert "type" in data[0]
        
    async def test_get_criterions_pagination(self, client, criterions):
        response = await client.get("/criterions/?limit=2&offset=1")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
        
        expected_ids = [c.id for c in criterions[1:3]]
        result_ids = [item["id"] for item in data]
        assert result_ids == expected_ids

    async def test_get_criterion_success(self, client, criterions):
        target_criterion = criterions[0]
        
        response = await client.get(f"/criterions/{target_criterion.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["id"] == target_criterion.id
        assert data["name"] == target_criterion.name

    async def test_get_criterion_not_found(self, client):
        response = await client.get("/criterions/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Критерия не существует"
