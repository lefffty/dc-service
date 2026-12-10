from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import CalculationRun
from tests.factories import (
    CalculationRunFactory,
    CalculationResultFactory,
    ProjectFactory,
    UserFactory,
)


async def test_relationship_between_calculation_run_and_project(db_session):
    project = ProjectFactory(name="Test project")
    calc_run = CalculationRunFactory(project=project)
    
    db_session.add_all([project, calc_run])
    await db_session.flush()
    run_id = calc_run.id
    proj_id = project.id
    await db_session.commit()

    stmt = (
        select(CalculationRun)
        .where(CalculationRun.id == run_id)
        .options(selectinload(CalculationRun.project))
    )
    result = await db_session.execute(stmt)
    fetched_run = result.scalar_one()

    assert fetched_run.project.id == proj_id


async def test_relationship_between_calculation_run_and_user(db_session):
    user = UserFactory(email="runner@example.com")
    calc_run = CalculationRunFactory(user=user)
    
    db_session.add_all([user, calc_run])
    await db_session.flush()
    run_id = calc_run.id
    user_id = user.id
    await db_session.commit()

    stmt = (
        select(CalculationRun)
        .where(CalculationRun.id == run_id)
        .options(selectinload(CalculationRun.user))
    )
    result = await db_session.execute(stmt)
    fetched_run = result.scalar_one()

    assert fetched_run.user.id == user_id


async def test_relationship_between_calculation_run_and_results(db_session):
    calc_run = CalculationRunFactory()
    
    res1 = CalculationResultFactory(run=calc_run)
    res2 = CalculationResultFactory(run=calc_run)
    
    db_session.add_all([calc_run, res1, res2])
    await db_session.flush()
    run_id = calc_run.id
    res1_id = res1.id
    res2_id = res2.id
    await db_session.commit()

    stmt = (
        select(CalculationRun)
        .where(CalculationRun.id == run_id)
        .options(selectinload(CalculationRun.calculation_results))
    )
    result = await db_session.execute(stmt)
    fetched_run = result.scalar_one()

    calc_results = list(fetched_run.calculation_results)

    assert len(calc_results) == 2
    assert [res.id for res in calc_results] == [res1_id, res2_id]
