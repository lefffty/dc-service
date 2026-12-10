from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, exists
from sqlalchemy.orm import selectinload

from app.models.company import Company
from app.models.project import Project
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyUpdate


class CompanyRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(Company)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def get_by_name(self, name: str) -> Optional[Company]:
        stmt = (
            select(Company)
            .where(Company.name == name)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, company_id: int) -> Optional[Company]:
        stmt = (
            select(Company)
            .where(Company.id == company_id)
            .options(selectinload(Company.projects))
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: CompanyCreate) -> Company:
        company = Company(**data.model_dump())
        self._db.add(company)
        await self._db.commit()
        return await self.get_by_id(company.id)

    async def update(self, company_id: int, data: CompanyUpdate) -> Optional[Company]:
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        if not update_data:
            return await self.get_by_id(company_id)

        stmt = (
            update(Company)
            .where(Company.id == company_id)
            .values(**update_data)
            .returning(Company)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, company_id: int) -> bool:
        company = await self.get_by_id(company_id)
        if not company:
            return False
        await self._db.delete(company)
        await self._db.commit()
        return True

    async def list(self, limit: int = 100, offset: int = 0) -> List[Company]:
        stmt = (
            select(Company)
            .offset(offset)
            .limit(limit)
            .options(selectinload(Company.projects))
        )
        results = await self._db.execute(stmt)
        return list(results.scalars().all())

    async def has_projects(self, company_id: int) -> bool:
        stmt = select(exists().where(Project.company_id == company_id))
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def has_users(self, company_id: int) -> bool:
        stmt = select(exists().where(User.company_id == company_id))
        result = await self._db.execute(stmt)
        return result.scalar_one()
