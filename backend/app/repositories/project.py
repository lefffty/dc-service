from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, select, func, update, delete

from app.models import (
    Criterion,
    Alternative,
    AlternativeCriterion, 
    Project,
    ProjectAlternative, 
    LinguisticEvaluation,
    ProjectCriterionEvaluation, 
)

from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def create(self, data: ProjectCreate) -> Project:
        project = Project(**data.model_dump())
        self._db.add(project)
        await self._db.commit()
        return project

    async def get_by_id(self, project_id: int) -> Optional[Project]:
        stmt = (
            select(Project)
            .where(Project.id == project_id)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def delete(self, project_id: int) -> bool:
        project = await self.get_by_id(project_id)
        if not project:
            return False
        await self._db.delete(project)
        await self._db.commit()
        return True

    async def update(self, project_id: int, data: ProjectUpdate) -> Optional[Project]:
        update_data = data.model_dump(exclude_none=True, exclude_unset=True)
        if not update_data:
            return await self.get_by_id(project_id)

        stmt = (
            update(Project)
            .where(Project.id == project_id)
            .values(**update_data)
            .returning(Project)
        )

        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def count(self) -> int:
        stmt = (
            select(func.count())
            .select_from(Project)
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def list(self, limit: int = 100, offset: int = 0) -> List[Project]:
        stmt = (
            select(Project)
            .limit(limit)
            .offset(offset)
        )
        results = await self._db.execute(stmt)
        return results.scalars().all()

    async def company_list(self, company_id: int, limit: int = 100, offset: int = 0) -> List[Project]:
        stmt = (
            select(Project)
            .where(Project.company_id == company_id)
            .limit(limit)
            .offset(offset)
        )
        results = await self._db.execute(stmt)
        return results.scalars().all()

    async def get_criterion_weights(self, project_id: int) -> List[List[ProjectCriterionEvaluation]]:
        stmt = (
            select(
                LinguisticEvaluation.lower_value,
                LinguisticEvaluation.median_value,
                LinguisticEvaluation.upper_value,
            )
            .join(
                ProjectCriterionEvaluation,
                ProjectCriterionEvaluation.evaluation_id == LinguisticEvaluation.id
            )
            .where(ProjectCriterionEvaluation.project_id == project_id)
            .order_by(ProjectCriterionEvaluation.criterion_id)
        )
        result = await self._db.execute(stmt)
        return [list(row) for row in result.all()]

    async def get_criterion_settings(self, project_id: int) -> list[dict]:
        stmt = (
            select(Criterion, ProjectCriterionEvaluation, LinguisticEvaluation)
            .outerjoin(
                ProjectCriterionEvaluation,
                and_(
                    ProjectCriterionEvaluation.criterion_id == Criterion.id,
                    ProjectCriterionEvaluation.project_id == project_id,
                ),
            )
            .outerjoin(
                LinguisticEvaluation,
                LinguisticEvaluation.id == ProjectCriterionEvaluation.evaluation_id,
            )
            .order_by(Criterion.id)
        )
        result = await self._db.execute(stmt)
        settings = []
        for criterion, project_setting, evaluation in result.all():
            settings.append({
                "criterion_id": criterion.id,
                "name": criterion.name,
                "description": criterion.description,
                "criterion_type": criterion.type,
                "weight_id": project_setting.evaluation_id if project_setting else None,
                "weight_name": evaluation.name if evaluation else None,
            })
        return settings

    async def get_project_alternatives_ids(self, project_id: int) -> List[int]:
        stmt = (
            select(Alternative.id)
            .join(ProjectAlternative, ProjectAlternative.alternative_id == Alternative.id)
            .where(ProjectAlternative.project_id == project_id)
        )
        results = await self._db.execute(stmt)
        return [row.id for row in results.all()]

    async def get_alternative_criterions_types(self, project_id: int) -> List[str]:
        stmt = (
            select(
                func.coalesce(
                    ProjectCriterionEvaluation.criterion_type,
                    Criterion.type,
                ),
                Criterion.id,
            )
            .select_from(AlternativeCriterion)
            .join(Criterion, Criterion.id == AlternativeCriterion.criterion_id)
            .outerjoin(
                ProjectCriterionEvaluation,
                and_(
                    ProjectCriterionEvaluation.project_id == project_id,
                    ProjectCriterionEvaluation.criterion_id == Criterion.id,
                ),
            )
            .where(AlternativeCriterion.project_id == project_id)
            .distinct()
            .order_by(Criterion.id)
        )
        result = await self._db.execute(stmt)
        return [row[0] for row in result.all()]

    async def has_alternative(self, project_id: int, alternative_id: int) -> Optional[ProjectAlternative]:
        stmt = (
            select(ProjectAlternative)
            .where(
                ProjectAlternative.alternative_id == alternative_id,
                ProjectAlternative.project_id == project_id
            )
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_alternative(self, project_id: int, alternative_id: int) -> ProjectAlternative:
        instance = ProjectAlternative(project_id=project_id, alternative_id=alternative_id)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def remove_alternative(self, project_id: int, alternative_id: int):
        instance = await self.has_alternative(project_id, alternative_id)
        if not instance:
            return False
        await self._db.delete(instance)
        await self._db.commit()
        return True

    async def alternatives_list(self, project_id: int) -> List[Alternative]:
        stmt = (
            select(Alternative)
            .join(ProjectAlternative, ProjectAlternative.alternative_id == Alternative.id)
            .where(ProjectAlternative.project_id == project_id)
        )
        results = await self._db.execute(stmt)
        return results.scalars().all()

    async def get_matrix(self, project_id: int) -> list[AlternativeCriterion]:
        stmt = (
            select(AlternativeCriterion)
            .where(AlternativeCriterion.project_id == project_id)
        )
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def update_matrix(self, project_id: int, items: list) -> None:
        await self._db.execute(
            delete(AlternativeCriterion).where(AlternativeCriterion.project_id == project_id)
        )
        new_records = [
            AlternativeCriterion(
                project_id=project_id,
                alternative_id=item.alternative_id,
                criterion_id=item.criterion_id,
                evaluation_id=item.evaluation_id,
            )
            for item in items
        ]
        self._db.add_all(new_records)
        await self._db.commit()

    async def update_weights(self, project_id: int, items: list) -> None:
        await self._db.execute(
            delete(ProjectCriterionEvaluation).where(ProjectCriterionEvaluation.project_id == project_id)
        )
        new_records = [
            ProjectCriterionEvaluation(
                project_id=project_id,
                criterion_id=item.criterion_id,
                evaluation_id=item.weight_id,
                criterion_type=item.criterion_type,
            )
            for item in items
        ]
        self._db.add_all(new_records)
        await self._db.commit()
