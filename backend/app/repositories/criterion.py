from typing import Optional, List

from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.criterion import Criterion
from app.schemas.criterion import CriterionCreate, CriterionUpdate


class CriterionRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(Criterion)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def create(self, data: CriterionCreate) -> Criterion:
        evaluation = Criterion(**data.model_dump())
        self._db.add(evaluation)
        await self._db.commit()
        return evaluation

    async def update(self, criterion_id: int, data: CriterionUpdate) -> Optional[Criterion]:
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        if not update_data:
            return await self.get_by_id(criterion_id)

        stmt = (
            update(Criterion)
            .where(Criterion.id == criterion_id)
            .values(**update_data)
            .returning(Criterion)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, criterion_id: int) -> bool:
        evaluation = await self.get_by_id(criterion_id)
        if not evaluation:
            return False
        await self._db.delete(evaluation)
        await self._db.commit()
        return True

    async def get_by_id(self, criterion_id: int) -> Optional[Criterion]:
        stmt = (
            select(Criterion)
            .where(Criterion.id == criterion_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, limit: int = 100, offset: int = 0) -> List[Criterion]:
        stmt = (
            select(Criterion)
            .offset(offset)
            .limit(limit)
        )
        results = await self._db.execute(stmt)
        return list(results.scalars().all())
