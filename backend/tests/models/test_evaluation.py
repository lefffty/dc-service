from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import LinguisticEvaluation

from tests.factories import LinguisticEvaluationFactory, ProjectCriterionEvaluationFactory


async def test_relationship_between_evaluation_and_pce(db_session):
    evaluation = LinguisticEvaluationFactory()
    pce1 = ProjectCriterionEvaluationFactory(evaluation=evaluation)
    pce2 = ProjectCriterionEvaluationFactory(evaluation=evaluation)
    db_session.add_all([evaluation, pce1, pce2])
    await db_session.flush()
    evaluation_id = evaluation.id
    await db_session.commit()

    stmt = (
        select(LinguisticEvaluation)
        .where(LinguisticEvaluation.id == evaluation_id)
        .options(selectinload(LinguisticEvaluation.criterion_evaluations))
    )
    results = await db_session.execute(stmt)

    evaluations = list(results.scalar_one().criterion_evaluations)

    assert len(evaluations) == 2
