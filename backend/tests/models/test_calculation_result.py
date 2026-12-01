from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import CalculationResult
from tests.factories import (AlternativeFactory, CalculationResultFactory,
                             ProjectFactory)


async def test_relationship_between_calculation_result_and_project(db_session):
    project = ProjectFactory(name="Test project")
    calc_res = CalculationResultFactory(project=project)
    db_session.add_all([project, calc_res])
    await db_session.flush()
    calc_res_id = calc_res.id
    proj_id = project.id
    await db_session.commit()

    stmt = (
        select(CalculationResult)
        .where(CalculationResult.id == calc_res_id)
        .options(selectinload(CalculationResult.project))
    )
    result = await db_session.execute(stmt)

    assert result.scalar_one().project.id == proj_id


async def test_relationship_between_calculation_result_and_alternative(db_session):
    alternative = AlternativeFactory(name="Test project")
    calc_res = CalculationResultFactory(alternative=alternative)
    db_session.add_all([alternative, calc_res])
    await db_session.flush()
    alt_id = alternative.id
    calc_res_id = calc_res.id
    await db_session.commit()

    stmt = (
        select(CalculationResult)
        .where(CalculationResult.id == calc_res_id)
        .options(selectinload(CalculationResult.alternative))
    )
    result = await db_session.execute(stmt)

    assert result.scalar_one().alternative.id == alt_id
