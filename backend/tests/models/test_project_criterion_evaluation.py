from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import ProjectCriterionEvaluation
from tests.factories import (CriterionFactory, LinguisticEvaluationFactory,
                             ProjectCriterionEvaluationFactory, ProjectFactory)


async def test_relationship_between_pce_and_project(db_session):
    project = ProjectFactory()
    pce = ProjectCriterionEvaluationFactory(project=project)
    db_session.add_all([project, pce])
    await db_session.flush()
    project_id = project.id
    await db_session.commit()

    stmt = (
        select(ProjectCriterionEvaluation)
        .where(ProjectCriterionEvaluation.project_id == project_id)
        .options(selectinload(ProjectCriterionEvaluation.project))
    )
    result = await db_session.execute(stmt)

    assert result.scalars().first().project.id == project_id


async def test_relationship_between_pce_and_criterion(db_session):
    criterion = CriterionFactory()
    pce = ProjectCriterionEvaluationFactory(criterion=criterion)
    db_session.add_all([criterion, pce])
    await db_session.flush()
    criterion_id = criterion.id
    await db_session.commit()

    stmt = (
        select(ProjectCriterionEvaluation)
        .where(ProjectCriterionEvaluation.criterion_id == criterion_id)
        .options(selectinload(ProjectCriterionEvaluation.criterion))
    )
    result = await db_session.execute(stmt)

    assert result.scalars().first().criterion.id == criterion_id


async def test_relationship_between_pce_and_evaluation(db_session):
    evaluation = LinguisticEvaluationFactory()
    pce = ProjectCriterionEvaluationFactory(evaluation=evaluation)
    db_session.add_all([evaluation, pce])
    await db_session.flush()
    evaluation_id = evaluation.id
    await db_session.commit()

    stmt = (
        select(ProjectCriterionEvaluation)
        .where(ProjectCriterionEvaluation.evaluation_id == evaluation_id)
        .options(selectinload(ProjectCriterionEvaluation.evaluation))
    )
    result = await db_session.execute(stmt)

    assert result.scalars().first().evaluation.id == evaluation_id
