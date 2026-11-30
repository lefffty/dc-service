from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import Project

from tests.factories import CompanyFactory, ProjectFactory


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
