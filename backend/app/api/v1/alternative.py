import logging

from fastapi import HTTPException, APIRouter, status

from app.api.dependencies import DatabaseDependency, RequireAuth
from app.repositories.alternative import AlternativeRepository
from app.schemas.alternative import AlternativeCreate, AlternativeUpdate, AlternativeResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alternatives", tags=["alternatives"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=AlternativeResponse)
async def create_alternative(data: AlternativeCreate, db: DatabaseDependency, requester_id: RequireAuth):
    repo = AlternativeRepository(db)
    created = await repo.create(data)
    logger.info(
        "Была добавлена альтернатива alternative_id=%d пользователем requester_id=%d",
        created.id, requester_id,
        extra={"user_id": requester_id}
    )
    return created


@router.patch("/{alternative_id}", status_code=status.HTTP_200_OK, response_model=AlternativeResponse)
async def update_alternatve(alternative_id: int, data: AlternativeUpdate, db: DatabaseDependency, requester_id: RequireAuth):
    repo = AlternativeRepository(db)
    if not await repo.get_by_id(alternative_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альтернативы не существует"
        )
    updated = await repo.update(alternative_id, data)
    logger.info(
        "Была обновлена информации об альтернативы alternative_id=%d пользователем requester_id=%d",
        alternative_id, requester_id,
        extra={"user_id": requester_id}
    )
    return updated


@router.delete("/{alternative_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alternative(alternative_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    repo = AlternativeRepository(db)
    if not await repo.get_by_id(alternative_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Альтернативы не существует"            
        )
    await repo.delete(alternative_id)
    logger.info(
        "Была удалена альтернатива alternative_id=%d пользователем requester_id=%d",
        alternative_id, requester_id,
        extra={"user_id": requester_id},
    )
    return None
