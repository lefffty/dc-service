import logging
from typing import List

from fastapi import HTTPException, APIRouter, Query, status

from app.repositories.role import RoleRepository
from app.api.dependencies import DatabaseDependency, RequireAdmin
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/role", tags=["role"])


@router.get("/", status_code=status.HTTP_200_OK, response_model=List[RoleResponse])
async def get_roles(
    db: DatabaseDependency, 
    limit: int = Query(default=100), 
    offset: int = Query(default=0)
):
    repo = RoleRepository(db)
    roles = await repo.list(limit, offset)
    logger.info(
        "Был запрошен публичный список ролей пользователей"
    )
    return roles


@router.get("/{role_id}", status_code=status.HTTP_200_OK, response_model=RoleResponse)
async def get_role(role_id: int, db: DatabaseDependency, requester_id: RequireAdmin):
    repo = RoleRepository(db)
    role = await repo.get_by_id(role_id)

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Роли не существует"
        )

    logger.info(
        "Была запрошена информация о роли role_id=%d: requester_id=%d",
        role_id, requester_id,
        extra={"user_id": requester_id}
    )
    return role


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=RoleResponse)
async def create_role(data: RoleCreate, db: DatabaseDependency, requester_id: RequireAdmin):
    repo = RoleRepository(db)
    if await repo.get_by_name(data.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Роль с таким названием уже существует"
        )
    if await repo.get_by_slug(data.slug):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Роль с такой меткой уже существует"
        )

    created = await repo.create(data)
    logger.info(
        "Была создана роль role_id=%d администратором requester_id=%d",
        created.id, requester_id,
        extra={"user_id": requester_id}
    )
    return created
        


@router.patch(
    "/{role_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoleResponse,
)
async def update_role(role_id: int, data: RoleUpdate, db: DatabaseDependency, requester_id: RequireAdmin):
    repo = RoleRepository(db)

    role = await repo.get_by_id(role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Роли не существует"
        )

    if data.name and data.name != role.name and await repo.get_by_name(data.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Роль с таким названием уже существует"
        )
    if data.slug and data.slug != role.slug and await repo.get_by_slug(data.slug):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Роль с такой меткой уже существует"
        )

    updated = await repo.update(role_id, data)
    logger.info(
        "Была обновлена информация о роли role_id=%d администратором requester_id=%d",
        updated.id, role_id,
        extra={"user_id": requester_id}
    )
    return updated


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_role(role_id: int, db: DatabaseDependency, requester_id: RequireAdmin):
    repo = RoleRepository(db)

    if not await repo.get_by_id(role_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Роли не существует"
        )

    if await repo.has_users(role_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить роль, для которой назначены пользователи"
        )

    await repo.delete(role_id)
    logger.info(
        "Была удалена роль role_id=%d администратором requester_id=%d",
        role_id, requester_id,
        extra={"user_id": requester_id},
    )
    return None
