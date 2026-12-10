from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User, CalculationRun
from tests.factories import RoleFactory, UserFactory, CalculationRunFactory


async def test_relationship_between_user_and_role(db_session: AsyncSession):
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


async def test_relationship_between_user_and_calculation_runs(db_session: AsyncSession):
    user = UserFactory(email="test_runner@example.com")
    
    run1 = CalculationRunFactory(user=user)
    run2 = CalculationRunFactory(user=user)
    
    db_session.add_all([user, run1, run2])
    await db_session.flush()
    
    user_id = user.id
    run1_id = run1.id
    run2_id = run2.id
    await db_session.commit()

    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.calculation_runs))
    )
    result = await db_session.execute(stmt)
    fetched_user = result.scalar_one()

    runs = list(fetched_user.calculation_runs)
    
    assert len(runs) == 2
    assert [run.id for run in runs] == [run1_id, run2_id]


async def test_cascade_delete_user_removes_runs(db_session: AsyncSession):
    user = UserFactory()
    run = CalculationRunFactory(user=user)
    
    db_session.add_all([user, run])
    await db_session.commit()
    
    run_id = run.id
    
    await db_session.delete(user)
    await db_session.commit()
    
    assert await db_session.get(CalculationRun, run_id) is None
