from typing import List
from unittest.mock import patch, AsyncMock

from app.repositories.alternative import AlternativeRepository
from app.models.alternative import Alternative
from app.schemas.alternative import AlternativeUpdate

from tests.factories import (
    AlternativeFactory,
    AlternativeCreateFactory,
    AlternativeUpdateFactory,
    AlternativeCriterionFactory
)


class TestAlternativeRepository:
    async def test_get_alternative_criterion_weights(
        self,
        alternative_repo: AlternativeRepository,
        alternatives: List[AlternativeFactory],
        alternative_criterion: List[AlternativeCriterionFactory],
    ):
        results = await alternative_repo.get_alternative_criterion_weights(
            alternative_id=alternatives[0].id
        )

        assert len(results) == 3

    async def test_count(
        self, 
        alternative_repo: AlternativeRepository, 
        alternatives: List[AlternativeFactory]
    ):
        result = await alternative_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        alternative_repo: AlternativeRepository, 
        alternatives: List[Alternative]
    ):
        evaluation_id = alternatives[0].id
        instance = await alternative_repo.get_by_id(evaluation_id)
        assert instance

    async def test_get_by_id_returns_none(self, alternative_repo: AlternativeRepository):
        evaluation_id = 9999
        instance = await alternative_repo.get_by_id(evaluation_id)
        assert not instance 

    async def test_create(self, alternative_repo: AlternativeRepository):
        data = AlternativeCreateFactory.build()
        evaluation = await alternative_repo.create(data)
        assert evaluation
        assert await alternative_repo.count() == 1

    async def test_update(
        self,
        alternative_repo: AlternativeRepository,
        alternatives: List[AlternativeFactory]
    ):
        evaluation_id = alternatives[0].id
        data = AlternativeUpdateFactory.build()
        evaluation = await alternative_repo.update(evaluation_id, data)
        assert evaluation

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        alternative_repo: AlternativeRepository, 
        alternatives: List[AlternativeFactory]
    ):
        evaluation_id = alternatives[0].id
        data = AlternativeUpdate()

        with patch.object(
            alternative_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await alternative_repo.update(evaluation_id, data)
            
        mock_get_by_id.assert_called_once()
        assert not result

    async def test_delete_returns_true_if_evaluation_exists(
        self, 
        alternative_repo: AlternativeRepository, 
        alternatives: List[AlternativeFactory],
    ):
        evaluation_id = alternatives[0].id

        result = await alternative_repo.delete(evaluation_id)
        
        assert result

    async def test_delete_returns_false_if_evaluation_does_not_exist(
        self,
        alternative_repo: AlternativeRepository
    ):
        evaluation_id = 9999

        result = await alternative_repo.delete(evaluation_id)
        
        assert not result


    async def test_list(
        self,
        alternative_repo: AlternativeRepository,
        alternatives: List[AlternativeFactory]
    ):
        result = await alternative_repo.count()

        assert result == 3
