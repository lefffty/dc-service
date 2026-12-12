from fastapi import status
from app.models import AlternativeCriterion, ProjectCriterionEvaluation


class TestProjectMatrixAndWeights:

    async def test_get_matrix_success(self, client, project, alternative_criterion):
        response = await client.get(f"/projects/{project.id}/matrix")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 9
        assert "alternative_id" in data[0]
        assert "criterion_id" in data[0]
        assert "evaluation_id" in data[0]

    async def test_get_matrix_project_not_found(self, client):
        response = await client.get("/projects/9999/matrix")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_update_matrix_success(self, client, project, alternatives, criterions, evaluations, db_session):
        payload = {
            "items": [
                {"alternative_id": alternatives[0].id, "criterion_id": criterions[0].id, "evaluation_id": evaluations[0].id},
                {"alternative_id": alternatives[1].id, "criterion_id": criterions[1].id, "evaluation_id": evaluations[1].id}
            ]
        }
        
        response = await client.put(f"/projects/{project.id}/matrix", json=payload)
        
        assert response.status_code == status.HTTP_200_OK, response.json()
        assert response.json()["status"] == "success"
        
        from sqlalchemy import select
        stmt = select(AlternativeCriterion).where(AlternativeCriterion.project_id == project.id)
        result = await db_session.execute(stmt)
        records = result.scalars().all()
        
        assert len(records) == 2
        assert records[0].alternative_id == alternatives[0].id

    async def test_update_matrix_project_not_found(self, client):
        payload = {"items": []}
        response = await client.put("/projects/9999/matrix", json=payload)
        assert response.status_code == status.HTTP_404_NOT_FOUND, response.json()

    async def test_update_weights_success(self, client, project, criterions, evaluations, db_session):
        payload = {
            "items": [
                {"criterion_id": criterions[0].id, "weight_id": evaluations[0].id},
                {
                    "criterion_id": criterions[1].id,
                    "weight_id": evaluations[1].id,
                    "criterion_type": "benefit",
                }
            ]
        }
        
        response = await client.put(f"/projects/{project.id}/weights", json=payload)
        
        assert response.status_code == status.HTTP_200_OK, response.json()
        assert response.json()["status"] == "success"
        
        from sqlalchemy import select
        stmt = select(ProjectCriterionEvaluation).where(ProjectCriterionEvaluation.project_id == project.id)
        result = await db_session.execute(stmt)
        records = result.scalars().all()
        
        assert len(records) == 2
        assert records[0].criterion_id == criterions[0].id
        assert records[0].evaluation_id == evaluations[0].id
        assert records[1].criterion_type.value == "benefit"

        settings_response = await client.get(f"/projects/{project.id}/settings")
        settings = {item["criterion_id"]: item for item in settings_response.json()}
        assert settings[criterions[1].id]["criterion_type"] == "benefit"

    async def test_update_weights_project_not_found(self, client):
        payload = {"items": []}
        response = await client.put("/projects/9999/weights", json=payload)
        assert response.status_code == status.HTTP_404_NOT_FOUND, response.json()
    