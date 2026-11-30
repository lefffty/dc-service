from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import Company

from tests.factories import UserFactory, CompanyFactory, ProjectFactory


async def test_relationship_between_company_and_project(db_session, set_session):
    company = CompanyFactory(name="Test name")
    proj1 = ProjectFactory(name="Test proj1", company=company)
    proj2 = ProjectFactory(name="Test proj2", company=company)
    db_session.add_all([company, proj1, proj2])
    await db_session.flush()
    company_id = company.id
    await db_session.commit()

    stmt = (
        select(Company)
        .where(Company.id == company_id)
        .options(selectinload(Company.projects))
    )
    result = await db_session.execute(stmt)

    projects = list(result.scalar_one().projects)

    assert len(projects) == 2
    assert projects[0].name == "Test proj1"
    assert projects[1].name == "Test proj2"


async def test_relationship_between_company_and_user(db_session, set_session):
    company = CompanyFactory(name="Test name")
    user1 = UserFactory(company=company)
    user2 = UserFactory(company=company)
    db_session.add_all([company, user1, user2])
    await db_session.flush()
    company_id = company.id
    user_id1 = user1.id
    user_id2 = user2.id
    await db_session.commit()

    stmt = (
        select(Company)
        .where(Company.id == company_id)
        .options(selectinload(Company.users))
    )
    result = await db_session.execute(stmt)

    users = list(result.scalar_one().users)

    assert len(users) == 2
    assert users[0].id == user_id1
    assert users[1].id == user_id2
