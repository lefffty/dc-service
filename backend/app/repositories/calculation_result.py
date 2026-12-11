from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select

from app.models import CalculationResult
from app.schemas.calculation_result import CalculationResultCreate
from app.models.calculation_result import CalculationResult


class CalculationResultRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_records_count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(CalculationResult)
        )
        total_count = await self._db.execute(stmt)
        return total_count.scalar_one()

    async def create(self, data: CalculationResultCreate) -> CalculationResult:
        calc_result = CalculationResult(**data.model_dump())
        self._db.add(calc_result)
        await self._db.commit()
        return calc_result

    async def bulk_create(self, data_list: list[CalculationResultCreate]) -> List[CalculationResult]:
        calc_results = [CalculationResult(**data.model_dump()) for data in data_list]
        self._db.add_all(calc_results)
        await self._db.commit()
        return calc_results

    async def get_by_run_id(self, run_id: int) -> List[CalculationResult]:
        stmt = (
            select(CalculationResult)
            .where(
                CalculationResult.run_id == run_id, 
            )
            .order_by(CalculationResult.id)
        )
        results = await self._db.execute(stmt)
        return results.scalars().all()

    async def get_by_run_id_and_alternative_ids(self, run_id: int, alternative_ids: list[int]) -> List[CalculationResult]:
        stmt = (
            select(CalculationResult)
            .where(
                CalculationResult.run_id == run_id, 
                CalculationResult.alternative_id.in_(alternative_ids)
            )
            .order_by(CalculationResult.id)
        )
        results = await self._db.execute(stmt)
        return results.scalars().all()
