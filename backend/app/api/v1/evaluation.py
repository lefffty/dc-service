import logging
from typing import List

from fastapi import HTTPException, APIRouter, status, Query

from app.api.dependencies import DatabaseDependency, RequireAuth
from app.schemas.linguistic_evaluation import (
    LinguisticEvaluationResponse,
    LinguisticEvaluationCreate,
    LinguisticEvaluationUpdate,
)
from app.repositories.linguistic_evaluation import (
    LinguisticEvaluationRepository
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.get("/", response_model=List[LinguisticEvaluationResponse], status_code=status.HTTP_200_OK)
async def get_evaluations(
    db: DatabaseDependency, 
    requester_id: RequireAuth,
    limit: int = Query(default=100), 
    offset: int = Query(default=0)
):
    repo = LinguisticEvaluationRepository(db)
    evaluations = await repo.list(limit, offset)
    logger.info(
        "Был запрошен список лингвистических оценок пользователем requester_id=%d",
        requester_id,
        extra={"user_id": requester_id}
    )
    return evaluations


@router.post("/", response_model=LinguisticEvaluationResponse, status_code=status.HTTP_201_CREATED)
async def create_evaluation(
    data: LinguisticEvaluationCreate, 
    db: DatabaseDependency, 
    requester_id: RequireAuth
):
    repo = LinguisticEvaluationRepository(db)
    created = await repo.create(data)
    
    logger.info(
        "Была создана лингвистическая оценка evaluation_id=%d пользователем requester_id=%d",
        created.id, requester_id,
        extra={"user_id": requester_id}
    )
    return created


@router.patch("/{evaluation_id}", response_model=LinguisticEvaluationResponse, status_code=status.HTTP_200_OK)
async def update_evaluation(
    evaluation_id: int, 
    data: LinguisticEvaluationUpdate, 
    db: DatabaseDependency, 
    requester_id: RequireAuth
):
    repo = LinguisticEvaluationRepository(db)

    if not await repo.get_by_id(evaluation_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Оценки не существует"
        )

    updated = await repo.update(evaluation_id, data)
    logger.info(
        "Была обновлена информация о лингвистической оценке evaluation_id=%d пользователем requester_id=%d",
        evaluation_id, requester_id,
        extra={"user_id": requester_id}
    )
    return updated


@router.delete("/{evaluation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_evaluation(
    evaluation_id: int, 
    db: DatabaseDependency, 
    requester_id: RequireAuth
):
    repo = LinguisticEvaluationRepository(db)

    if not await repo.get_by_id(evaluation_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Оценки не существует"            
        )

    await repo.delete(evaluation_id)
    logger.info(
        "Была удалена лингвистическая оценка evaluation_id=%d пользователем requester_id=%d",
        evaluation_id, requester_id,
        extra={"user_id": requester_id},
    )
    return None
