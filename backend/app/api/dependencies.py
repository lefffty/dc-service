import logging
from typing import Annotated, Callable

from authx import TokenPayload
from fastapi import Depends, Request, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import auth
from app.core.security import get_crypt_context
from app.db.engine import AsyncSessionLocal
from app.db.session import get_session
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository

logger = logging.getLogger(__name__)

DatabaseDependency = Annotated[AsyncSessionLocal, Depends(get_session)]
LoginDependency = Annotated[OAuth2PasswordRequestForm, Depends()]
CryptContextDependency = Annotated[CryptContext, Depends(get_crypt_context)]
TokenPayloadDependency = Annotated[TokenPayload, Depends(auth.access_token_required)]


async def _is_admin(requester_id: int, db: AsyncSession) -> bool:
    admin_id = await RoleRepository(db).get_admin_id()
    user = await UserRepository(db).get_by_id(requester_id)
    return user.role_id == admin_id


async def get_requester_id(token: TokenPayloadDependency) -> int:
    if not token or not token.sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    return int(token.sub)


async def get_admin_id(
    requester_id: Annotated[int, Depends(get_requester_id)],
    db: DatabaseDependency,
) -> int:
    if await _is_admin(requester_id, db):
        return requester_id

    logger.warning(
        "Отказано в доступе, требуются права администратора: requester_id=%d",
        requester_id,
        extra={"user_id": requester_id}
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Требуются права администратора",
    )

RequireAdmin = Annotated[int, Depends(get_admin_id)]
RequireAuth = Annotated[int, Depends(get_requester_id)]
