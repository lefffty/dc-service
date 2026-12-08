from typing import List
from unittest.mock import AsyncMock, patch

from app.repositories.linguistic_evaluation import LinguisticEvaluationRepository
from app.models.linguistic_evaluation import LinguisticEvaluation
from app.schemas.linguistic_evaluation import LinguisticEvaluationUpdate

from tests.factories import (
    LinguisticEvaluationCreateFactory,
    LinguisticEvaluationUpdateFactory,
    LinguisticEvaluationFactory
)


class TestLinguisticEvaluationRepository:
    async def test_count(
        self, 
        evaluation_repo: LinguisticEvaluationRepository, 
        evaluations: List[LinguisticEvaluationFactory]
    ):
        result = await evaluation_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        evaluation_repo: LinguisticEvaluationRepository, 
        evaluations: List[LinguisticEvaluation]
    ):
        evaluation_id = evaluations[0].id
        instance = await evaluation_repo.get_by_id(evaluation_id)
        assert instance

    async def test_get_by_id_returns_none(self, evaluation_repo: LinguisticEvaluationRepository):
        evaluation_id = 9999
        instance = await evaluation_repo.get_by_id(evaluation_id)
        assert not instance 

    async def test_create(self, evaluation_repo: LinguisticEvaluationRepository):
        data = LinguisticEvaluationCreateFactory.build()
        evaluation = await evaluation_repo.create(data)
        assert evaluation
        assert await evaluation_repo.count() == 1

    async def test_update(
        self,
        evaluation_repo: LinguisticEvaluationRepository,
        evaluations: List[LinguisticEvaluationFactory]
    ):
        evaluation_id = evaluations[0].id
        data = LinguisticEvaluationUpdateFactory.build()
        evaluation = await evaluation_repo.update(evaluation_id, data)
        assert evaluation

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        evaluation_repo: LinguisticEvaluationRepository, 
        evaluations: List[LinguisticEvaluationFactory]
    ):
        evaluation_id = evaluations[0].id
        data = LinguisticEvaluationUpdate()

        with patch.object(
            evaluation_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await evaluation_repo.update(evaluation_id, data)
            
        mock_get_by_id.assert_called_once()
        assert not result

    async def test_delete_returns_true_if_evaluation_exists(
        self, 
        evaluation_repo: LinguisticEvaluationRepository, 
        evaluations: List[LinguisticEvaluationFactory],
    ):
        evaluation_id = evaluations[0].id

        result = await evaluation_repo.delete(evaluation_id)
        
        assert result

    async def test_delete_returns_false_if_evaluation_does_not_exist(
        self,
        evaluation_repo: LinguisticEvaluationRepository
    ):
        evaluation_id = 9999

        result = await evaluation_repo.delete(evaluation_id)
        
        assert not result


    async def test_list(
        self,
        evaluation_repo: LinguisticEvaluationRepository,
        evaluations: List[LinguisticEvaluationFactory]
    ):
        result = await evaluation_repo.count()

        assert result == 3
