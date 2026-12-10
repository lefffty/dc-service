import logging

from typing import List, Optional

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.linguistic_evaluation import LinguisticEvaluation
from app.models.alternative_criterion import AlternativeCriterion
from app.models.alternative import Alternative
from app.schemas.alternative import AlternativeCreate, AlternativeUpdate


logger = logging.getLogger(__name__)


class AlternativeRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, alternative_id: int) -> Optional[Alternative]:
        stmt = (
            select(Alternative)
            .where(Alternative.id == alternative_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: AlternativeCreate) -> Alternative:
        evaluation = Alternative(**data.model_dump())
        self._db.add(evaluation)
        await self._db.commit()
        return evaluation

    async def update(self, alternative_id: int, data: AlternativeUpdate) -> Optional[Alternative]:
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        if not update_data:
            return await self.get_by_id(alternative_id)

        stmt = (
            update(Alternative)
            .where(Alternative.id == alternative_id)
            .values(**update_data)
            .returning(Alternative)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, alternative_id: int) -> bool:
        evaluation = await self.get_by_id(alternative_id)
        if not evaluation:
            return False
        await self._db.delete(evaluation)
        await self._db.commit()
        return True 

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(Alternative)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def list(self, limit: int = 100, offset: int = 0) -> List[Alternative]:
        stmt = (
            select(Alternative)
            .offset(offset)
            .limit(limit)
        )
        results = await self._db.execute(stmt)
        return list(results.scalars().all())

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
