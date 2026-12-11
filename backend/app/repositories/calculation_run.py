from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select

from app.models.calculation_run import CalculationRun
from app.schemas.calculation_run import CalculationRunCreate


class CalculationRunRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_records_count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(CalculationRun)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def get_by_id(self, run_id: int) -> Optional[CalculationRun]:
        stmt = (
            select(CalculationRun)
            .where(CalculationRun.id == run_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: CalculationRunCreate) -> CalculationRun:
        calc_run = CalculationRun(**data.model_dump())
        self._db.add(calc_run)
        await self._db.commit()
        return calc_run

    async def bulk_create(self, data: List[CalculationRunCreate]) -> List[CalculationRun]:
        calc_runs = [CalculationRun(**data_dict.model_dump()) for data_dict in data]
        self._db.add_all(calc_runs)
        await self._db.commit()
        return calc_runs
