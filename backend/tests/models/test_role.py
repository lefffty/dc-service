from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import Role

from tests.factories import RoleFactory, UserFactory


async def test_relationship_between_role_and_user(db_session):
    role = RoleFactory()
    user1 = UserFactory(role=role)
    user2 = UserFactory(role=role)
    db_session.add_all([role, user1, user2])
    await db_session.flush()
    role_id = role.id
    user1_id = user1.id
    user2_id = user2.id
    await db_session.commit()

    stmt = select(Role).where(Role.id == role_id).options(selectinload(Role.users))
    result = await db_session.execute(stmt)

    users = list(result.scalar_one().users)

    assert len(users) == 2
    assert [user.id for user in users] == [user1_id, user2_id]
