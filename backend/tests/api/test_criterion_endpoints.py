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
