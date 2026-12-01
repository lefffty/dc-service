from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import LinguisticEvaluation
from tests.factories import (AlternativeCriterionFactory,
                             LinguisticEvaluationFactory,
                             ProjectCriterionEvaluationFactory)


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


async def test_relationship_between_evaluation_and_ac(db_session):
    evaluation = LinguisticEvaluationFactory()
    ac1 = AlternativeCriterionFactory(evaluation=evaluation)
    ac2 = AlternativeCriterionFactory(evaluation=evaluation)
    db_session.add_all([evaluation, ac1, ac2])
    await db_session.flush()
    evaluation_id = evaluation.id
    await db_session.commit()

    stmt = (
        select(LinguisticEvaluation)
        .where(LinguisticEvaluation.id == evaluation_id)
        .options(selectinload(LinguisticEvaluation.alternative_criteria))
    )
    results = await db_session.execute(stmt)

    evaluations = list(results.scalar_one().alternative_criteria)

    assert len(evaluations) == 2
