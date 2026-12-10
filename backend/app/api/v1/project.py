import logging
from typing import List

from fastapi import HTTPException, APIRouter, Query, status

from app.repositories.project import ProjectRepository
from app.repositories.company import CompanyRepository
from app.api.dependencies import DatabaseDependency, RequireAuth
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("/company/{company_id}", status_code=status.HTTP_200_OK, response_model=List[ProjectResponse])
async def get_projects(company_id: int, db: DatabaseDependency, requester_id: RequireAuth, limit: int = Query(default=100), offset: int = Query(default=0)):
    company_repo = CompanyRepository(db)

    if not await company_repo.get_by_id(company_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Компании не существует"
        )

    project_repo = ProjectRepository(db)
    projects = await project_repo.company_list(company_id, limit, offset)
    logger.info(
        "Была запрошена информация о проектах компании company_id=%d: requester_id=%d",
        company_id, requester_id,
        extra={"user_id": requester_id}
    )
    return projects


@router.get("/{project_id}", status_code=status.HTTP_200_OK, response_model=ProjectResponse)
async def get_project(project_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    project_repo = ProjectRepository(db)
    project = await project_repo.get_by_id(project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проекта не существует"
        )
    logger.info(
        "Была запрошена информация о проекте project_id=%d: requester_id=%d",
        project_id, requester_id,
        extra={"user_id": requester_id}
    )
    return project


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ProjectResponse)
async def create_project(data: ProjectCreate, db: DatabaseDependency, requester_id: RequireAuth):
    company_repo = CompanyRepository(db)

    if not await company_repo.get_by_id(data.company_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Компании не существует"
        )

    project_repo = ProjectRepository(db)

    created = await project_repo.create(data)
    logger.info(
        "Был создан проект project_id=%d пользователем requester_id=%d",
        created.id, requester_id,
        extra={"user_id": requester_id}
    )
    return created


@router.patch("/{project_id}", status_code=status.HTTP_200_OK, response_model=ProjectResponse)
async def update_project(project_id: int, data: ProjectUpdate, db: DatabaseDependency, requester_id: RequireAuth):
    company_repo = CompanyRepository(db)

    if not await company_repo.get_by_id(data.company_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Компании не существует"
        )        

    project_repo = ProjectRepository(db)

    if not await project_repo.get_by_id(project_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проекта не существует"
        )

    updated = await project_repo.update(project_id, data)
    logger.info(
        "Была обновлена информации о проекте project_id=%d пользователем requester_id=%d",
        project_id, requester_id,
        extra={"user_id": requester_id}
    )
    
    return updated
    


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    project_repo = ProjectRepository(db)

    if not await project_repo.get_by_id(project_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Проекта не существует"
        )

    await project_repo.delete(project_id)
    logger.info(
        "Был удален проект project_id=%d пользователем requester_id=%d",
        project_id, requester_id,
        extra={"user_id": requester_id}
    )
    return None
