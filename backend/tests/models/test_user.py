from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import User

from tests.factories import UserFactory, RoleFactory


async def test_relationship_between_user_and_role(db_session):
    role = RoleFactory()
    user = UserFactory(role=role)
    db_session.add_all([role, user])
    await db_session.flush()
    user_id = user.id
    role_id = role.id
    await db_session.commit()

    stmt = select(User).where(User.id == user_id).options(selectinload(User.role))
    result = await db_session.execute(stmt)

    role = result.scalar_one().role

    assert role.id == role_id
