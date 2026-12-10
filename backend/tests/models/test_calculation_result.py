from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import CalculationResult, CalculationRun
from tests.factories import (
    AlternativeFactory, 
    CalculationResultFactory,
    CalculationRunFactory,
    ProjectFactory
)


async def test_relationship_between_calculation_result_and_project(db_session):
    project = ProjectFactory(name="Test project")
    
    calc_run = CalculationRunFactory(project=project)
    
    calc_res = CalculationResultFactory(run=calc_run)
    
    db_session.add_all([project, calc_run, calc_res])
    await db_session.flush()
    calc_res_id = calc_res.id
    proj_id = project.id
    await db_session.commit()

    stmt = (
        select(CalculationResult)
        .where(CalculationResult.id == calc_res_id)
        .options(
            selectinload(CalculationResult.run).selectinload(CalculationRun.project)
        )
    )
    result = await db_session.execute(stmt)
    fetched_res = result.scalar_one()

    assert fetched_res.run.project.id == proj_id


async def test_relationship_between_calculation_result_and_alternative(db_session):
    alternative = AlternativeFactory(name="Test alternative")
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
    fetched_res = result.scalar_one()

    assert fetched_res.alternative.id == alt_id
