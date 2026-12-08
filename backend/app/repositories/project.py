import logging

from typing import Sequence, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import distinct_on

from app.models import (
    Criterion,
    Alternative,
    AlternativeCriterion, 
    ProjectAlternative, 
    LinguisticEvaluation,
    ProjectCriterionEvaluation, 
)


logger = logging.getLogger(__name__)


class ProjectRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_criterion_weights(self, project_id: int) -> Sequence[ProjectCriterionEvaluation]:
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
        )
        result = await self._db.execute(stmt)
        return [list(row) for row in result.all()]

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
            select(Criterion.type)
            .join(AlternativeCriterion.criterion)
            .where(AlternativeCriterion.project_id == project_id)
            .ext(
                distinct_on(AlternativeCriterion.criterion_id)
            )
        )
        result = await self._db.execute(stmt)
        return [row[0] for row in result.all()]
