from fastapi import status

from app.models.linguistic_evaluation import LinguisticEvaluation
from tests.factories import (
    LinguisticEvaluationCreateFactory, 
    LinguisticEvaluationUpdateFactory
)


class TestLinguisticEvaluationEndpoints:

    async def test_get_evaluations_success(self, client, evaluations):
        response = await client.get("/evaluations/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert "name" in data[0]

    async def test_create_evaluation_success(self, client):
        data = LinguisticEvaluationCreateFactory.build()
        payload = data.model_dump() 
        
        response = await client.post("/evaluations/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        res_data = response.json()
        assert res_data["name"] == data.name
        assert res_data["lower_value"] == data.lower_value
        assert res_data["median_value"] == data.median_value
        assert res_data["upper_value"] == data.upper_value

    async def test_update_evaluation_success(self, client, evaluations):
        evaluation = evaluations[0]
        data = LinguisticEvaluationUpdateFactory.build(name="Обновленная оценка")
        payload = data.model_dump()
        
        response = await client.patch(f"/evaluations/{evaluation.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Обновленная оценка"

    async def test_update_evaluation_not_found(self, client):
        data = LinguisticEvaluationUpdateFactory.build()
        payload = data.model_dump()
        
        response = await client.patch("/evaluations/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Оценки не существует"

    async def test_delete_evaluation_success(self, client, evaluations, db_session):
        evaluation = evaluations[0]
        
        response = await client.delete(f"/evaluations/{evaluation.id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(LinguisticEvaluation, evaluation.id) is None

    async def test_delete_evaluation_not_found(self, client):
        response = await client.delete("/evaluations/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Оценки не существует"
