import logging

from typing import List 

from app.models.linguistic_evaluation import LinguisticEvaluation
from app.models.alternative_criterion import AlternativeCriterion
from app.models.criterion import Criterion

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


logger = logging.getLogger(__name__)


class AlternativeRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_alternative_criterion_weights(self, alternative_id: int) -> List[float, float, float]:
        stmt = (
            select(
                LinguisticEvaluation.lower_value,
                LinguisticEvaluation.median_value,
                LinguisticEvaluation.upper_value,
            )
            .join(AlternativeCriterion.evaluation)
            .where(AlternativeCriterion.alternative_id == alternative_id)
        )
        result = (await self._db.execute(stmt)).all()
        if not result:
            return []
        return [list(row) for row in result]
