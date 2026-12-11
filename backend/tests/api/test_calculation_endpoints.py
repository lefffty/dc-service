from unittest.mock import patch, AsyncMock
from fastapi import status

from app.models.calculation_run import CalculationRun
from tests.factories import (
    CalculationRunFactory,
    CalculationResultFactory,
    AlternativeFactory,
)


class TestCalculationEndpoints:

    
    @patch("app.services.topsis.FuzzyTopsisService.evaluate", new_callable=AsyncMock)
    async def test_evaluate_success(self, mock_evaluate, client, project):
        mock_evaluate.return_value = {"status": "success", "run_id": 1}
        
        response = await client.post(f"/calculation/{project.id}/evaluate")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "success", "run_id": 1}
        
        mock_evaluate.assert_called_once_with(project.id, 1)

    async def test_evaluate_project_not_found(self, client):
        response = await client.post("/calculation/9999/evaluate")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Проекта не существует"

    async def test_get_run_results_success(self, client, db_session):
        run = CalculationRunFactory()
        result = CalculationResultFactory(run=run)
        db_session.add_all([run, result])
        await db_session.commit()

        response = await client.get(f"/calculation/runs/{run.id}/results")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == result.id
        assert data[0]["run_id"] == run.id

    async def test_get_run_results_not_found(self, client):
        response = await client.get("/calculation/runs/9999/results")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Прогон не найден"

    
    async def test_compare_success(self, client, db_session):
        run = CalculationRunFactory()
        alt1 = AlternativeFactory()
        alt2 = AlternativeFactory()
        
        res1 = CalculationResultFactory(run=run, alternative=alt1)
        res2 = CalculationResultFactory(run=run, alternative=alt2)
        
        db_session.add_all([run, alt1, alt2, res1, res2])
        await db_session.commit()

        params = {"alternative_ids": [alt1.id, alt2.id]}
        response = await client.get(f"/calculation/runs/{run.id}/compare", params=params)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2

    async def test_compare_run_not_found(self, client):
        params = {"alternative_ids": [1, 2]}
        response = await client.get("/calculation/runs/9999/compare", params=params)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Прогон не найден"

    async def test_compare_alternative_not_found(self, client, db_session):
        run = CalculationRunFactory()
        db_session.add(run)
        await db_session.commit()

        params = {"alternative_ids": [9999]}
        response = await client.get(f"/calculation/runs/{run.id}/compare", params=params)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Альтернативы не существует"
