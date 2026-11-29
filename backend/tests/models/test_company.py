from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import Company, Project


async def test_relationship_between_company_and_project(db_session):
    company = Company(name="Test name")
    proj1 = Project(name="Test proj1", company=company)
    proj2 = Project(name="Test proj2", company=company)
    db_session.add_all([company, proj1, proj2])
    await db_session.flush()
    company_id = company.id
    await db_session.commit()

    stmt = select(Company).where(Company.id == company_id).options(selectinload(Company.projects))
    result = await db_session.execute(stmt)

    projects = list(result.scalar_one().projects)

    assert len(projects) == 2
    assert projects[0].name == "Test proj1"
    assert projects[1].name == "Test proj2"

