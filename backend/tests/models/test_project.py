from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Project
from tests.factories import (AlternativeCriterionFactory, AlternativeFactory,
                             CalculationResultFactory, CompanyFactory,
                             ProjectAlternativeFactory,
                             ProjectCriterionEvaluationFactory, ProjectFactory)


async def test_relationship_between_project_and_company(db_session):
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


async def test_relationship_between_project_and_calculation_results(db_session):
    project = ProjectFactory(name="Test project")
    alt1 = CalculationResultFactory(project=project)
    alt2 = CalculationResultFactory(project=project)
    db_session.add_all([project, alt1, alt2])
    await db_session.flush()
    project_id = project.id
    alt1_id = alt1.id
    alt2_id = alt2.id
    await db_session.commit()

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.calculation_results))
    )
    result = await db_session.execute(stmt)

    alt_s = list(result.scalar_one().calculation_results)

    assert len(alt_s) == 2
    assert [alt.id for alt in alt_s] == [alt1_id, alt2_id]


async def test_relationship_between_project_and_pce(db_session):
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


async def test_project_has_alternative_criteria(db_session):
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


async def test_relationship_between_project_and_alternatives(db_session):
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
