from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Alternative
from tests.factories import (
    AlternativeFactory, 
    CalculationResultFactory, 
    CalculationRunFactory,
    ProjectAlternativeFactory,
    ProjectFactory,
)


async def test_relationship_between_alternative_and_calculation_results(db_session):
    alternative = AlternativeFactory(name="Test project")
    calc_run = CalculationRunFactory()
    
    calc_res = CalculationResultFactory(alternative=alternative, run=calc_run)
    
    db_session.add_all([alternative, calc_run, calc_res])
    await db_session.flush()
    
    calc_res_id = calc_res.id
    alt_id = alternative.id
    run_id = calc_run.id
    await db_session.commit()

    stmt = (
        select(Alternative)
        .where(Alternative.id == alt_id)
        .options(selectinload(Alternative.calculation_results))
    )
    result = await db_session.execute(stmt)

    calc_results = list(result.scalar_one().calculation_results)

    assert len(calc_results) == 1
    assert calc_results[0].id == calc_res_id
    assert calc_results[0].run_id == run_id


async def test_relationship_between_alternative_and_projects(db_session):
    project = ProjectFactory()
    alternative = AlternativeFactory()
    pa = ProjectAlternativeFactory(project=project, alternative=alternative)

    db_session.add_all([project, alternative, pa])
    await db_session.flush()
    project_id = project.id
    alt_id = alternative.id
    await db_session.commit()

    stmt = (
        select(Alternative)
        .where(Alternative.id == alt_id)
        .options(selectinload(Alternative.projects))
    )
    result = await db_session.execute(stmt)
    fetched_alt = result.scalar_one()

    assert len(fetched_alt.projects) == 1
    assert fetched_alt.projects[0].id == project_id
