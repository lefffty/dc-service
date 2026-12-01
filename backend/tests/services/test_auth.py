import pytest

from app.core.exceptions import AuthorizationException
from tests.conftest import HASHED_VALUE
from tests.factories.company import CompanyFactory
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory, UserRegisterFactory

TEST_EMAIL = "brigante2004@yandex.ru"
TEST_PASSWORD = "test_password1234"


class TestAuthService:
    def test_verify_password_returns_true(self, auth_service):
        assert auth_service.verify_password("hello_world", HASHED_VALUE)

    def test_hash_password_returns(self, auth_service):
        assert auth_service.hash_password("hello_world") == HASHED_VALUE

    def test_create_token(self, auth_service):
        assert auth_service.create_token(str(1), email=TEST_EMAIL) == "my_token"

    async def test_authenticate_user_is_successful(self, db_session, auth_service):
        user = UserFactory(email=TEST_EMAIL, password=TEST_PASSWORD)
        db_session.add(user)
        await db_session.commit()

        result = await auth_service.authenticate(TEST_EMAIL, TEST_PASSWORD)

        assert result

    async def test_authenticate_user_is_not_successful_is_user_is_not_registered(self, db_session, auth_service):
        with pytest.raises(AuthorizationException):
            _ = await auth_service.authenticate(TEST_EMAIL, TEST_PASSWORD)

    async def test_register_user_is_not_successful_if_such_email_is_registered(self, db_session, auth_service):
        user = UserFactory(email=TEST_EMAIL, password=TEST_PASSWORD)
        db_session.add(user)
        await db_session.commit()
        user_register = UserRegisterFactory.build(email=TEST_EMAIL)

        with pytest.raises(AuthorizationException):
            _ = await auth_service.register(user_register)

    async def test_register_user_is_successful(self, db_session, auth_service):
        role = RoleFactory()
        company = CompanyFactory()
        db_session.add_all([role, company])
        await db_session.flush()
        role_id = role.id
        company_id = company.id
        await db_session.commit()

        user_register = UserRegisterFactory.build(email=TEST_EMAIL, role_id=role_id, company_id=company_id)

        result = await auth_service.register(user_register)

        assert result

    async def test_authenticate_user_is_not_successful_when_password_is_wrong(
        self, db_session, auth_service, mock_bcrypt_context
    ):
        user = UserFactory(email=TEST_EMAIL, password=HASHED_VALUE)
        db_session.add(user)
        await db_session.commit()

        mock_bcrypt_context.verify.return_value = False

        with pytest.raises(AuthorizationException):
            _ = await auth_service.authenticate(TEST_EMAIL, "wrong_password")
