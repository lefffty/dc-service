import pytest_asyncio

from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.models import Base
from app.core import get_settings

from tests.factories import (
    UserFactory,
    ProjectFactory,
    CompanyFactory,
    RoleFactory,
    AlternativeFactory,
    CalculationResultFactory,
    CriterionFactory,
    LinguisticEvaluationFactory,
    ProjectCriterionEvaluationFactory,
    AlternativeCriterionFactory,
    ProjectAlternativeFactory,
)


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def db_engine():
    engine = create_async_engine(
        get_settings().test_db_uri, poolclass=NullPool, echo=True
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(db_engine):
    async_session_factory = async_sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with async_session_factory() as session:
        yield session


@pytest_asyncio.fixture(autouse=True)
async def set_session(db_session):
    for factory in (
        CompanyFactory,
        RoleFactory,
        ProjectFactory,
        UserFactory,
        AlternativeFactory,
        CriterionFactory,
        CalculationResultFactory,
        LinguisticEvaluationFactory,
        ProjectCriterionEvaluationFactory,
        AlternativeCriterionFactory,
        ProjectAlternativeFactory,
    ):
        factory._meta.sqlalchemy_session = db_session
