import logging
from typing import List, Annotated

from fastapi import HTTPException, APIRouter, Query, status

from app.api.dependencies import DatabaseDependency, RequireAuth
from app.repositories.project import ProjectRepository
from app.repositories.calculation_run import CalculationRunRepository
from app.repositories.calculation_result import CalculationResultRepository
from app.repositories.alternative import AlternativeRepository
from app.schemas.calculation_result import CalculationResultResponse
from app.services.topsis import FuzzyTopsisService

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/calculation", tags=["calculation"])


@router.post("/{project_id}/evaluate", status_code=status.HTTP_200_OK)
async def evaluate(project_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    project_repo = ProjectRepository(db)

    if not await project_repo.get_by_id(project_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проекта не существует"
        )

    alternative_repo = AlternativeRepository(db)
    calc_result_repo = CalculationResultRepository(db)
    calc_run_repo = CalculationRunRepository(db)

    service = FuzzyTopsisService(project_repo, alternative_repo, calc_result_repo, calc_run_repo)

    results = await service.evaluate(project_id, requester_id)
    logger.info(
        "Запущен расчет значений по алгоритму для проекта project_id=%d пользователем requester_id=%d",
        project_id, requester_id,
        extra={"user_id": requester_id},
    )
    return results


@router.get("/runs/{run_id}/results", status_code=status.HTTP_200_OK, response_model=List[CalculationResultResponse])
async def get_run_info(run_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    calc_run_repo = CalculationRunRepository(db)
    if not await calc_run_repo.get_by_id(run_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Прогон не найден"
        )

    calc_res_repo = CalculationResultRepository(db)
    results = await calc_res_repo.get_by_run_id(run_id)
    logger.info(
        "Запрошена информация о результатах прогона run_id=%d пользователем requester_id=%d",
        run_id, requester_id,
        extra={"user_id": requester_id}
    )
    return results


@router.get("/runs/{run_id}/compare", status_code=status.HTTP_200_OK, response_model=List[CalculationResultResponse])
async def compare(
    run_id: int, 
    db: DatabaseDependency, 
    alternative_ids: Annotated[List[int] | None, Query()] = None
):
    calc_run_repo = CalculationRunRepository(db)

    if not await calc_run_repo.get_by_id(run_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Прогон не найден"
        )

    if not alternative_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не были переданы ID альтернатив для сравнения"
        )
    
    alternative_repo = AlternativeRepository(db)

    for alternative_id in alternative_ids:

        if not await alternative_repo.get_by_id(alternative_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Альтернативы не существует"
            )
        
    calc_res_repo = CalculationResultRepository(db)
    results = await calc_res_repo.get_by_run_id_and_alternative_ids(run_id, alternative_ids)
    return results
