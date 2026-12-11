import inspect
from unittest.mock import MagicMock
from typing import List

import httpx
import pytest
import pytest_asyncio
from factory.alchemy import SQLAlchemyModelFactory
from passlib.context import CryptContext
from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

import tests.factories as factories_module
from app.core import get_settings
from app.api.dependencies import (
    get_requester_id,
    get_admin_id,
)
from app.db.session import get_session
from app.main import app
from app.models import Base
from app.repositories.token_blocklist import TokenBlockListRepository
from app.repositories.user import UserRepository
from app.repositories.project import ProjectRepository
from app.repositories.alternative import AlternativeRepository
from app.repositories.calculation_result import CalculationResultRepository
from app.repositories.calculation_run import CalculationRunRepository
from app.repositories.linguistic_evaluation import LinguisticEvaluationRepository
from app.repositories.criterion import CriterionRepository
from app.repositories.company import CompanyRepository
from app.repositories.role import RoleRepository
from app.services.auth import AuthService
from app.services.topsis import FuzzyTopsisService
from tests.factories import (
    CompanyFactory,
    RoleFactory, 
    UserFactory, 
    ProjectFactory, 
    CriterionFactory,
    AlternativeFactory,
    CalculationRunFactory,
    CalculationResultFactory,
    ProjectAlternativeFactory,
    LinguisticEvaluationFactory,
    AlternativeCriterionFactory,
    ProjectCriterionEvaluationFactory,
)

HASHED_VALUE = "f57ae3de5b14e2481d68de5f8a3080b22f0c0004d871e0b7b2bfff9b8e65749d"

TEST_EMAIL = "brigante2004@yandex.ru"
TEST_PASSWORD = "test_password1234"
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
HASHED_TEST_PASSWORD = bcrypt_context.hash(TEST_PASSWORD)


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def db_engine():
    engine = create_async_engine(
        get_settings().test_db_uri, poolclass=NullPool, echo=False
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(db_engine):
    connection = await db_engine.connect()
    transaction = await connection.begin()

    async_session_factory = async_sessionmaker(
        bind=connection,
        class_=AsyncSession,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    async with async_session_factory() as session:
        yield session

    await transaction.rollback()
    await connection.close()


@pytest.fixture
async def client(db_session):
    async def _override_get_session():
        yield db_session

    def _override_require_admin():
        return 1

    def _override_require_auth():
        return 1

    app.dependency_overrides[get_session] = _override_get_session
    app.dependency_overrides[get_admin_id] = _override_require_admin
    app.dependency_overrides[get_requester_id] = _override_require_auth

    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


def get_factories_list():
    factories = []

    for _, obj in inspect.getmembers(factories_module):
        if (
            inspect.isclass(obj)
            and issubclass(obj, SQLAlchemyModelFactory)
            and obj is not SQLAlchemyModelFactory
        ):
            factories.append(obj)

    return factories


@pytest_asyncio.fixture(autouse=True)
async def set_session(db_session):
    factories = get_factories_list()
    for factory in factories:
        factory._meta.sqlalchemy_session = db_session


@pytest_asyncio.fixture
async def test_user(db_session):
    user = UserFactory(email=TEST_EMAIL, password=HASHED_TEST_PASSWORD)
    db_session.add(user)
    await db_session.commit()
    return user


@pytest_asyncio.fixture
async def company(db_session):
    _company = CompanyFactory()
    db_session.add(_company)
    await db_session.commit()
    return _company


@pytest_asyncio.fixture
async def companies(db_session):
    companies = CompanyFactory.build_batch(size=3)
    db_session.add_all(companies)
    await db_session.commit()
    return companies


@pytest_asyncio.fixture
async def role(db_session, company):
    _role = RoleFactory(name="admin", slug="admin")
    db_session.add(_role)
    await db_session.commit()
    return _role


@pytest_asyncio.fixture
async def users(db_session, company, role):
    _users = UserFactory.build_batch(3, company=company, role=role)
    db_session.add_all(_users)
    await db_session.commit()
    return _users


@pytest_asyncio.fixture
async def roles(db_session):
    roles = RoleFactory.build_batch(3)
    db_session.add_all(roles)
    await db_session.commit()
    return roles


@pytest_asyncio.fixture
async def project(db_session: AsyncSession, company: CompanyFactory):
    project = ProjectFactory(company=company)
    db_session.add(project)
    await db_session.commit()
    return project


@pytest_asyncio.fixture
async def projects(db_session: AsyncSession, company: CompanyFactory):
    projects = ProjectFactory.build_batch(size=3, company=company)
    db_session.add_all(projects)
    await db_session.commit()
    return projects


@pytest_asyncio.fixture
async def criterions(db_session: AsyncSession) -> List[CriterionFactory]:
    _criterions = CriterionFactory.build_batch(3)
    db_session.add_all(_criterions)
    await db_session.commit()
    return _criterions


@pytest_asyncio.fixture
async def evaluations(db_session: AsyncSession):
    _evaluations = LinguisticEvaluationFactory.build_batch(3)
    db_session.add_all(_evaluations)
    await db_session.commit()
    return _evaluations


@pytest_asyncio.fixture
async def alternatives(db_session: AsyncSession):
    _alternatives = AlternativeFactory.build_batch(3)
    db_session.add_all(_alternatives)
    await db_session.commit()
    return _alternatives


@pytest_asyncio.fixture
async def project_criterion_evaluations(
    db_session: AsyncSession,
    project: ProjectFactory,
    criterions: List[CriterionFactory],
    evaluations: List[LinguisticEvaluationFactory],
) -> List[ProjectCriterionEvaluationFactory]:
    instances = []

    for criterion, evaluations in zip(criterions, evaluations):
        instance = ProjectCriterionEvaluationFactory(
            project=project,
            criterion=criterion,
            evaluation=evaluations,
        )
        instances.append(instance)

    db_session.add_all(instances)
    await db_session.commit()

    return instances


@pytest_asyncio.fixture
async def project_alternatives(
    db_session: AsyncSession,
    project: ProjectFactory,
    alternatives: List[AlternativeFactory]
):
    instances = []

    for alternative in alternatives:
        instance = ProjectAlternativeFactory(
            project=project,
            alternative=alternative
        )
        instances.append(instance)

    db_session.add_all(instances)
    await db_session.commit()

    return instances


@pytest_asyncio.fixture
async def alternative_criterion(
    db_session: AsyncSession,
    project: ProjectFactory,
    alternatives: List[AlternativeFactory],
    evaluations: List[LinguisticEvaluationFactory],
    criterions: List[CriterionFactory],
):
    instances = []
    
    for i, alternative in enumerate(alternatives):
        for j, criterion in enumerate(criterions):
            base = 1.0 + i + j * 0.5
            evaluation = LinguisticEvaluationFactory(
                lower_value=base,
                median_value=base + 1.0,
                upper_value=base + 2.0,
            )
            db_session.add(evaluation)
            await db_session.flush()
            instances.append(
                AlternativeCriterionFactory(
                    project=project,
                    alternative=alternative,
                    criterion=criterion,
                    evaluation=evaluation,
                )
            )

    db_session.add_all(instances)
    await db_session.commit()
    return instances


@pytest_asyncio.fixture
async def calculation_run(db_session: AsyncSession, project, test_user):
    _calc_run = CalculationRunFactory(project=project, user=test_user)
    db_session.add(_calc_run)
    await db_session.commit()
    return _calc_run


@pytest_asyncio.fixture
async def calculation_results(
    db_session: AsyncSession, 
    calculation_run: CalculationRunFactory, 
    alternatives: List[AlternativeFactory]
):
    instances: List[CalculationResultFactory] = []

    for i, alternative in enumerate(alternatives):
        instance = CalculationResultFactory(
            alternative=alternative,
            run=calculation_run,
            rank=i + 1,
        )
        instances.append(instance)

    db_session.add_all(instances)
    await db_session.commit()

    return instances


@pytest_asyncio.fixture
def user_credentials():
    return {
        "username": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }


@pytest.fixture
def user_repo(db_session):
    return UserRepository(db_session)


@pytest_asyncio.fixture
def token_blocklist_repo(db_session):
    return TokenBlockListRepository(db_session)


@pytest_asyncio.fixture
def project_repo(db_session):
    return ProjectRepository(db_session)


@pytest_asyncio.fixture
def alternative_repo(db_session):
    return AlternativeRepository(db_session)


@pytest_asyncio.fixture
def calc_result_repo(db_session):
    return CalculationResultRepository(db_session)


@pytest_asyncio.fixture
def evaluation_repo(db_session):
    return LinguisticEvaluationRepository(db_session)


@pytest_asyncio.fixture
def criterion_repo(db_session):
    return CriterionRepository(db_session)


@pytest_asyncio.fixture
def company_repo(db_session):
    return CompanyRepository(db_session)


@pytest_asyncio.fixture
def role_repo(db_session):
    return RoleRepository(db_session)


@pytest_asyncio.fixture
def calc_run_repo(db_session):
    return CalculationRunRepository(db_session)


@pytest.fixture
def mock_bcrypt_context():
    mock = MagicMock()
    mock.hash.return_value = HASHED_VALUE
    mock.verify.return_value = True
    return mock


@pytest.fixture
def mock_authx():
    mock = MagicMock()
    mock.create_access_token.return_value = "my_token"
    return mock


@pytest.fixture(autouse=True)
def auth_service(user_repo, mock_authx, mock_bcrypt_context):
    return AuthService(user_repo, mock_bcrypt_context, mock_authx)


@pytest.fixture(autouse=True)
def topsis_service(project_repo, alternative_repo, calc_result_repo, calc_run_repo):
    return FuzzyTopsisService(project_repo, alternative_repo, calc_result_repo, calc_run_repo)
