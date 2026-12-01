from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import AlternativeCriterion
from tests.factories import (AlternativeCriterionFactory, AlternativeFactory,
                             CriterionFactory, LinguisticEvaluationFactory,
                             ProjectFactory)


async def test_relationship_between_ac_and_location(db_session):
    alternative = AlternativeFactory()
    ac = AlternativeCriterionFactory(alternative=alternative)

    db_session.add_all([alternative, ac])
    await db_session.flush()
    alternative_id = alternative.id
    await db_session.commit()

    stmt = (
        select(AlternativeCriterion)
        .where(AlternativeCriterion.alternative_id == alternative_id)
        .options(selectinload(AlternativeCriterion.alternative))
    )
    result = await db_session.execute(stmt)
    fetched_ac = result.scalars().first()

    assert fetched_ac.alternative.id == alternative_id


async def test_relationship_between_ac_and_criterion(db_session):
    criterion = CriterionFactory()
    ac = AlternativeCriterionFactory(criterion=criterion)

    db_session.add_all([criterion, ac])
    await db_session.flush()
    criterion_id = criterion.id
    await db_session.commit()

    stmt = (
        select(AlternativeCriterion)
        .where(AlternativeCriterion.criterion_id == criterion_id)
        .options(selectinload(AlternativeCriterion.criterion))
    )
    result = await db_session.execute(stmt)
    fetched_ac = result.scalars().first()

    assert fetched_ac.criterion.id == criterion_id


async def test_relationship_between_ac_and_evaluation(db_session):
    evaluation = LinguisticEvaluationFactory()
    ac = AlternativeCriterionFactory(evaluation=evaluation)

    db_session.add_all([evaluation, ac])
    await db_session.flush()
    evaluation_id = evaluation.id
    await db_session.commit()

    stmt = (
        select(AlternativeCriterion)
        .where(AlternativeCriterion.evaluation_id == evaluation_id)
        .options(selectinload(AlternativeCriterion.evaluation))
    )
    result = await db_session.execute(stmt)
    fetched_ac = result.scalars().first()

    assert fetched_ac.evaluation.id == evaluation_id


async def test_relationship_between_ac_and_project(db_session):
    project = ProjectFactory()
    ac = AlternativeCriterionFactory(project=project)

    db_session.add_all([project, ac])
    await db_session.flush()
    project_id = project.id
    await db_session.commit()

    stmt = (
        select(AlternativeCriterion)
        .where(AlternativeCriterion.project_id == project_id)
        .options(selectinload(AlternativeCriterion.project))
    )
    result = await db_session.execute(stmt)
    fetched_ac = result.scalars().first()

    assert fetched_ac.project.id == project_id
