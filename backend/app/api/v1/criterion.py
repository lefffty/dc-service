import logging

from fastapi import HTTPException, APIRouter, status

from app.api.dependencies import DatabaseDependency, RequireAuth
from app.repositories.criterion import CriterionRepository 
from app.schemas.criterion import CriterionCreate, CriterionUpdate, CriterionResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/criterions", tags=["criterions"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=CriterionResponse)
async def create_criterion(data: CriterionCreate, db: DatabaseDependency, requester_id: RequireAuth):
    repo = CriterionRepository(db)
    created = await repo.create(data)
    
    logger.info(
        "Был создан критерий criterion_id=%d пользователем requester_id=%d",
        created.id, requester_id,
        extra={"user_id": requester_id}
    )
    return created


@router.patch("/{criterion_id}", status_code=status.HTTP_200_OK, response_model=CriterionResponse)
async def update_criterion(
    criterion_id: int, 
    data: CriterionUpdate, 
    db: DatabaseDependency, 
    requester_id: RequireAuth
):
    repo = CriterionRepository(db)

    if not await repo.get_by_id(criterion_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Критерия не существует"
        )

    updated = await repo.update(criterion_id, data)
    logger.info(
        "Была обновлена информация о критерии criterion_id=%d пользователем requester_id=%d",
        criterion_id, requester_id,
        extra={"user_id": requester_id}
    )
    return updated


@router.delete("/{criterion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_criterion(
    criterion_id: int, 
    db: DatabaseDependency, 
    requester_id: RequireAuth 
):
    repo = CriterionRepository(db)

    if not await repo.get_by_id(criterion_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Критерия не существует"            
        )

    await repo.delete(criterion_id)
    
    logger.info(
        "Был удален критерий criterion_id=%d пользователем requester_id=%d",
        criterion_id, requester_id,
        extra={"user_id": requester_id},
    )
    return None
