from typing import List
from unittest.mock import AsyncMock, patch

from app.repositories.criterion import CriterionRepository
from app.models.criterion import Criterion
from app.schemas.criterion import CriterionUpdate


from tests.factories import (
    CriterionFactory,
    CriterionCreateFactory,
    CriterionUpdateFactory
)


class TestCriterionRepository:
    async def test_count(
        self, 
        criterion_repo: CriterionRepository, 
        criterions: List[CriterionFactory]
    ):
        result = await criterion_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        criterion_repo: CriterionRepository, 
        criterions: List[Criterion]
    ):
        evaluation_id = criterions[0].id
        instance = await criterion_repo.get_by_id(evaluation_id)
        assert instance

    async def test_get_by_id_returns_none(self, criterion_repo: CriterionRepository):
        evaluation_id = 9999
        instance = await criterion_repo.get_by_id(evaluation_id)
        assert not instance 

    async def test_create(self, criterion_repo: CriterionRepository):
        data = CriterionCreateFactory.build()
        evaluation = await criterion_repo.create(data)
        assert evaluation
        assert await criterion_repo.count() == 1

    async def test_update(
        self,
        criterion_repo: CriterionRepository,
        criterions: List[CriterionFactory]
    ):
        evaluation_id = criterions[0].id
        data = CriterionUpdateFactory.build()
        evaluation = await criterion_repo.update(evaluation_id, data)
        assert evaluation

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        criterion_repo: CriterionRepository, 
        criterions: List[CriterionFactory]
    ):
        evaluation_id = criterions[0].id
        data = CriterionUpdate()

        with patch.object(
            criterion_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await criterion_repo.update(evaluation_id, data)
            
        mock_get_by_id.assert_called_once()
        assert not result

    async def test_delete_returns_true_if_evaluation_exists(
        self, 
        criterion_repo: CriterionRepository, 
        criterions: List[CriterionFactory],
    ):
        evaluation_id = criterions[0].id

        result = await criterion_repo.delete(evaluation_id)
        
        assert result

    async def test_delete_returns_false_if_evaluation_does_not_exist(
        self,
        criterion_repo: CriterionRepository
    ):
        evaluation_id = 9999

        result = await criterion_repo.delete(evaluation_id)
        
        assert not result


    async def test_list(
        self,
        criterion_repo: CriterionRepository,
        criterions: List[CriterionFactory]
    ):
        result = await criterion_repo.count()

        assert result == 3
