import logging

from fastapi import status, HTTPException
from fastapi.routing import APIRouter

from app.api.dependencies import RequireAuth, DatabaseDependency
from app.repositories.user import UserRepository
from app.schemas.auth import UserMe, UserUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=UserMe
)
async def profile(db: DatabaseDependency, requester_id: RequireAuth):
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(requester_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    logger.info(
        "Пользователь с id=%d успешно получил информацию о своем профиле", 
        requester_id, 
        extra={"user_id": requester_id}
    )
    return user


@router.patch(
    "/update",
    status_code=status.HTTP_200_OK,
    response_model=UserMe
)
async def update_profile(data: UserUpdate, db: DatabaseDependency, requester_id: RequireAuth):
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(requester_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    if data.email and data.email != user.email:
        existing_user = await user_repo.get_by_email(data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Пользователь с таким адресом электронной почты уже существует"
            )

    updated = await user_repo.update(requester_id, data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    logger.info(
        "Пользователь requester_id=%d изменил данные своего профиля",
        requester_id,
        extra={"user_id": requester_id},
    )
    return updated
