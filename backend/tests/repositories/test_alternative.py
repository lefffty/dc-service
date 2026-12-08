from typing import List

from app.repositories.alternative import AlternativeRepository
from app.models.criterion import CriterionType

from tests.factories import AlternativeFactory, AlternativeCriterionFactory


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
