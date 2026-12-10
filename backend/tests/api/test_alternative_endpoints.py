from fastapi import status

from app.models.alternative import Alternative
from tests.factories import AlternativeCreateFactory, AlternativeUpdateFactory


class TestAlternativeEndpoints:
    async def test_create_alternative_success(self, client):
        data = AlternativeCreateFactory.build()
        payload = data.model_dump()
        
        response = await client.post("/alternatives/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        res_data = response.json()
        assert res_data["name"] == data.name
        assert res_data["city"] == data.city
        assert "id" in res_data

    async def test_update_alternative_success(self, client, alternatives):
        alternative_id = alternatives[0].id
        data = AlternativeUpdateFactory.build(name="Новое имя локации")
        payload = data.model_dump()
        
        response = await client.patch(f"/alternatives/{alternative_id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Новое имя локации"

    async def test_update_alternative_not_found(self, client):
        data = AlternativeUpdateFactory.build()
        payload = data.model_dump()
        
        response = await client.patch("/alternatives/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Альтернативы не существует"

    async def test_delete_alternative_success(self, client, alternatives, db_session):
        alternative_id = alternatives[0].id
        response = await client.delete(f"/alternatives/{alternative_id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(Alternative, alternative_id) is None

    async def test_delete_alternative_not_found(self, client):
        response = await client.delete("/alternatives/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Альтернативы не существует"
