import logging

from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.schemas.auth import UserUpdate

logger = logging.getLogger(__name__)


class UserRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_count(self):
        stmt = select(func.count()).select_from(User)
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, user_id: int) -> Optional[User]:
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(User.company),
                selectinload(User.role),
            )
        )
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email).options(selectinload(User.role))
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def create(
        self,
        user: User
    ) -> User:
        self._db.add(user)
        await self._db.commit()
        return user

    async def update(self, user_id: int, data: UserUpdate) -> Optional[User]:
        update_data = data.model_dump(exclude_none=True, exclude_unset=True)
        if not update_data:
            return await self.get_by_id(user_id)

        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(**update_data)
            .returning(User.id)
        )
        result = await self._db.execute(stmt)
        updated_id = result.scalar_one_or_none()

        if not updated_id:
            return None
            
        await self._db.flush()
        await self._db.commit()

        return await self.get_by_id(updated_id)
