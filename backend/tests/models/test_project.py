from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Project, CalculationRun, CalculationResult
from tests.factories import (AlternativeCriterionFactory, AlternativeFactory,
                             CalculationResultFactory, CompanyFactory,
                             ProjectAlternativeFactory,
                             ProjectCriterionEvaluationFactory, ProjectFactory,
                             CalculationRunFactory
)


async def test_relationship_between_project_and_company(db_session: AsyncSession):
    company = CompanyFactory(name="Test name")
    project = ProjectFactory(name="Test project", company=company)
    db_session.add_all([company, project])
    await db_session.flush()
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project.id)
        .options(selectinload(Project.company))
    )
    result = await db_session.execute(stmt)

    assert result.scalar().company.name == "Test name"


async def test_relationship_between_project_and_calculation_results(db_session: AsyncSession):
    project = ProjectFactory(name="Test project")
    
    calc_run = CalculationRunFactory(project=project)
    
    res1 = CalculationResultFactory(run=calc_run)
    res2 = CalculationResultFactory(run=calc_run)
    
    db_session.add_all([project, calc_run, res1, res2])
    await db_session.flush()
    
    project_id = project.id
    res1_id = res1.id
    res2_id = res2.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(
            selectinload(Project.calculation_runs)
            .selectinload(CalculationRun.calculation_results)
        )
    )
    result = await db_session.execute(stmt)
    fetched_project = result.scalar_one()

    assert len(fetched_project.calculation_runs) == 1
    fetched_run = fetched_project.calculation_runs[0]
    
    calc_results = list(fetched_run.calculation_results)

    assert len(calc_results) == 2
    assert [res.id for res in calc_results] == [res1_id, res2_id]


async def test_relationship_between_project_and_pce(db_session: AsyncSession):
    project = ProjectFactory()
    pce1 = ProjectCriterionEvaluationFactory(project=project)
    pce2 = ProjectCriterionEvaluationFactory(project=project)
    db_session.add_all([project, pce1, pce2])
    await db_session.flush()
    project_id = project.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.criterion_evaluations))
    )
    results = await db_session.execute(stmt)

    evaluations = list(results.scalar_one().criterion_evaluations)

    assert len(evaluations) == 2


async def test_project_has_alternative_criteria(db_session: AsyncSession):
    project = ProjectFactory()
    ac1 = AlternativeCriterionFactory(project=project)
    ac2 = AlternativeCriterionFactory(project=project)

    db_session.add_all([project, ac1, ac2])
    await db_session.flush()
    project_id = project.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.alternative_criteria))
    )
    result = await db_session.execute(stmt)
    fetched_project = result.scalar_one()

    assert len(fetched_project.alternative_criteria) == 2


async def test_relationship_between_project_and_alternatives(db_session: AsyncSession):
    project = ProjectFactory()
    alternative = AlternativeFactory()
    pa = ProjectAlternativeFactory(project=project, alternative=alternative)

    db_session.add_all([project, alternative, pa])
    await db_session.flush()
    project_id = project.id
    alt_id = alternative.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.alternatives))
    )
    result = await db_session.execute(stmt)
    fetched_project = result.scalar_one()

    assert len(fetched_project.alternatives) == 1
    assert fetched_project.alternatives[0].id == alt_id


async def test_relationship_between_project_and_calculation_runs(db_session: AsyncSession):
    project = ProjectFactory(name="Test Project for Runs")
    
    run1 = CalculationRunFactory(project=project)
    run2 = CalculationRunFactory(project=project)
    
    db_session.add_all([project, run1, run2])
    await db_session.flush()
    
    project_id = project.id
    run1_id = run1.id
    run2_id = run2.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.calculation_runs))
    )
    result = await db_session.execute(stmt)
    fetched_project = result.scalar_one()

    runs = list(fetched_project.calculation_runs)
    
    assert len(runs) == 2
    assert [run.id for run in runs] == [run1_id, run2_id]


async def test_cascade_delete_project_removes_runs_and_results(db_session: AsyncSession):
    project = ProjectFactory()
    
    run = CalculationRunFactory(project=project)
    result = CalculationResultFactory(run=run)
    
    db_session.add_all([project, run, result])
    await db_session.commit()
    
    run_id = run.id
    result_id = result.id
    
    await db_session.delete(project)
    await db_session.commit()
    
    assert await db_session.get(CalculationRun, run_id) is None
    assert await db_session.get(CalculationResult, result_id) is None
