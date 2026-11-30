from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import Criterion

from tests.factories import CriterionFactory, ProjectCriterionEvaluationFactory


async def test_relationship_between_criterion_and_pce(db_session):
    criterion = CriterionFactory()
    pce1 = ProjectCriterionEvaluationFactory(criterion=criterion)
    db_session.add_all([criterion, pce1])
    await db_session.flush()
    criterion_id = criterion.id
    await db_session.commit()

    stmt = (
        select(Criterion)
        .where(Criterion.id == criterion_id)
        .options(selectinload(Criterion.criterion_evaluations))
    )
    results = await db_session.execute(stmt)

    evaluations = list(results.scalar_one().criterion_evaluations)

    assert len(evaluations) == 1
