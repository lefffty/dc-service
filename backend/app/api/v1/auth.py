import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import (CryptContextDependency, DatabaseDependency,
                                  LoginDependency, TokenPayloadDependency, RequireAuth)
from app.core.auth import auth
from app.core.exceptions import AuthorizationException
from app.repositories.token_blocklist import TokenBlockListRepository
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository
from app.schemas.auth import UserMe, UserRegister, UserResponse
from app.services.auth import AuthService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
)
async def login(form: LoginDependency, db: DatabaseDependency, bcrypt_context: CryptContextDependency):
    user_repo = UserRepository(db)
    service = AuthService(user_repo, bcrypt_context, auth)
    try:
        user = await service.authenticate(form.username, form.password)
    except AuthorizationException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    token = service.create_token(str(user.id), email=user.email)
    logger.info("Пользователь с id=%d успешно вошел с систему", user.id, extra={"user_id": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
    }


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout(payload: TokenPayloadDependency, db: DatabaseDependency):
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Вы не вошли в систему"
        )
    jti = payload.jti
    if not jti:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    token_repo = TokenBlockListRepository(db)
    await token_repo.create(jti=jti)
    user_id = payload.sub
    logger.info("Пользователь с id=%s вышел из системы", user_id, extra={"user_id": user_id})
    return {
        "message": "Вы успешно вышли из системы",
    }


@router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse
)
async def signup(user_register: UserRegister, db: DatabaseDependency, bcrypt_context: CryptContextDependency):
    admin_role_id = await RoleRepository(db).get_admin_id()
    if user_register.role_id == admin_role_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя зарегистрировать пользователя с ролью администратора",
        )

    user_repo = UserRepository(db)
    service = AuthService(user_repo, bcrypt_context, auth)
    try:
        user = await service.register(user_register)
    except AuthorizationException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    user_id = user.id
    logger.info(
        "Пользователь с id=%d успешно зарегистрировался в системе", 
        user_id, 
        extra={"user_id": user_id}
    )
    return user


@router.get(
    "/me",
    status_code=status.HTTP_200_OK,
    response_model=UserMe
)
async def me(db: DatabaseDependency, requester_id: RequireAuth):
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(requester_id)
    logger.info(
        "Пользователь с id=%d успешно получил информацию о своем профиле", 
        user.id, 
        extra={"user_id": requester_id}
    )
    return user
