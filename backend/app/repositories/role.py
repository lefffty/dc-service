from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, exists

from app.core.constants import RoleConsts
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate, RoleUpdate


class RoleRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(Role)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def get_by_id(self, role_id: int) -> Optional[Role]:
        stmt = (
            select(Role)
            .where(Role.id == role_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Role]:
        stmt = (
            select(Role)
            .where(Role.name == name)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Optional[Role]:
        stmt = (
            select(Role)
            .where(Role.slug == slug)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: RoleCreate) -> Role:
        role = Role(**data.model_dump())
        self._db.add(role)
        await self._db.commit()
        return role

    async def update(self, role_id: int, data: RoleUpdate) -> Optional[Role]:
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        if not update_data:
            return await self.get_by_id(role_id)

        stmt = (
            update(Role)
            .where(Role.id == role_id)
            .values(**update_data)
            .returning(Role)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, role_id: int) -> bool:
        role = await self.get_by_id(role_id)
        if not role:
            return False
        await self._db.delete(role)
        await self._db.commit()
        return True

    async def list(self, limit: int = 100, offset: int = 0) -> List[Role]:
        stmt = (
            select(Role)
            .offset(offset)
            .limit(limit)
        )
        results = await self._db.execute(stmt)
        return list(results.scalars().all())

    async def get_admin_id(self) -> Optional[int]:
        stmt = (
            select(Role.id)
            .where(Role.slug == RoleConsts.ADMIN_SLUG)
        )
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def has_users(self, role_id: int) -> bool:
        stmt = (
            select(exists().where(User.role_id == role_id))
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()
