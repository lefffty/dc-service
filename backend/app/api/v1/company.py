import logging
from typing import List

from fastapi import HTTPException, APIRouter, Query, status

from app.api.dependencies import DatabaseDependency, RequireAdmin
from app.repositories.company import CompanyRepository
from app.schemas.company import CompanyResponse, CompanyCreate, CompanyUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/company", tags=["company"])


@router.get("/", response_model=List[CompanyResponse], status_code=status.HTTP_200_OK)
async def get_companies(
    db: DatabaseDependency, 
    requester_id: RequireAdmin, 
    limit: int = Query(default=100), 
    offset: int = Query(default=0)
):
    repo = CompanyRepository(db)
    companies = await repo.list(limit, offset)
    logger.info(
        "Был запрошен список зарегистрированных в системе компаний пользователем requester_id=%d",
        requester_id,
        extra={"user_id": requester_id}
    )
    return companies


@router.get("/{company_id}", response_model=CompanyResponse, status_code=status.HTTP_200_OK)
async def get_company(
    company_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = CompanyRepository(db)
    company = await repo.get_by_id(company_id)

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Компании не существует",
        )

    logger.info(
        "Была запрошена информация о компании company_id=%d пользователем requester_id=%d",
        company_id, requester_id,
        extra={"user_id": requester_id},
    )
    return company


@router.post("/", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    data: CompanyCreate,
    db: DatabaseDependency, 
    requester_id: RequireAdmin
):
    repo = CompanyRepository(db)

    if await repo.get_by_name(data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Компания с таким названием уже существует",
        )
    
    company = await repo.create(data)
    logger.info(
        "Администратор requester_id=%d создал компанию с company_id=%d",
        requester_id, company.id,
        extra={"user_id": requester_id}
    )
    return company


@router.patch("/{company_id}", response_model=CompanyResponse, status_code=status.HTTP_200_OK)
async def update_company(
    company_id: int,
    data: CompanyUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin
):
    repo = CompanyRepository(db)

    if not await repo.get_by_id(company_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
        )

    updated = await repo.update(company_id, data)
    logger.info(
        "Администратор requester_id=%d обновил данные о компании company_id=%d",
        requester_id, company_id,
        extra={"user_id": requester_id}
    )
    return updated


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = CompanyRepository(db)

    if not await repo.get_by_id(company_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Компании не существует",
        )

    if await repo.has_projects(company_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить компанию, для которой назначены проекты",
        )

    if await repo.has_users(company_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить компанию, для которой назначены пользователи",
        )

    await repo.delete(company_id)
    logger.info(
        "Администратор requester_id=%d удалил компанию company_id=%d",
        requester_id, company_id,
        extra={"user_id": requester_id},
    )
    return None
