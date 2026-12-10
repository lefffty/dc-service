from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func

from app.models.linguistic_evaluation import LinguisticEvaluation
from app.schemas.linguistic_evaluation import LinguisticEvaluationCreate, LinguisticEvaluationUpdate


class LinguisticEvaluationRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, evaluation_id: int) -> Optional[LinguisticEvaluation]:
        stmt = (
            select(LinguisticEvaluation)
            .where(LinguisticEvaluation.id == evaluation_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(LinguisticEvaluation)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def create(self, data: LinguisticEvaluationCreate) -> LinguisticEvaluation:
        evaluation = LinguisticEvaluation(**data.model_dump())
        self._db.add(evaluation)
        await self._db.commit()
        return evaluation

    async def update(self, evaluation_id: int, data: LinguisticEvaluationUpdate) -> Optional[LinguisticEvaluation]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(evaluation_id)

        stmt = (
            update(LinguisticEvaluation)
            .where(LinguisticEvaluation.id == evaluation_id)
            .values(**update_data)
            .returning(LinguisticEvaluation)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, evaluation_id: int) -> bool:
        evaluation = await self.get_by_id(evaluation_id)
        if not evaluation:
            return False
        await self._db.delete(evaluation)
        await self._db.commit()
        return True

    async def list(self, limit: int = 100, offset: int = 0) -> List[LinguisticEvaluation]:
        stmt = (
            select(LinguisticEvaluation)
            .offset(offset)
            .limit(limit)
        )
        results = await self._db.execute(stmt)
        return list(results.scalars().all())
