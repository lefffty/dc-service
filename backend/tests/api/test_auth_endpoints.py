from unittest.mock import patch

from fastapi import status

from app.repositories.user import UserRepository

from tests.conftest import TEST_EMAIL
from tests.factories.user import UserRegisterFactory


class TestAuthenticationEndpoints:
    async def test_login_success(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["access_token"] is not None
        assert response.json()["token_type"] == "bearer"

    async def test_login_invalid_email(self, client, test_user, user_credentials):
        user_credentials.update({"username": "test_email"})
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.json()
        assert response.json()["detail"] == "Вы не прошли аутентификацию: неверный логин или пароль"

    async def test_login_invalid_password(self, client, test_user, user_credentials):
        user_credentials.update({"password": "test_email"})
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.json()
        assert response.json()["detail"] == "Вы не прошли аутентификацию: неверный логин или пароль"

    async def test_login_missing_fields(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            json=user_credentials.pop("password"),
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_logout_empty_token(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/logout",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    async def test_logout_success(self, client, test_user, user_credentials):
        response = await client.post(
            "/auth/login",
            data=user_credentials,
        )
        token = response.json()["access_token"]

        response = await client.post(
            "/auth/logout",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

    async def test_register_success(self, client, company, role):
        response = await client.post(
            "/role/",
            json={"name": "Аналитик", "slug": "analyst"},
        )
        user_register = UserRegisterFactory.build(
            role_id=response.json()["id"],
            company_id=company.id,
        )

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump(),
        )

        assert response.status_code == status.HTTP_201_CREATED

    async def test_register_rejects_admin_role(self, client, company, role):
        role.name = "Platform Administrator"
        user_register = UserRegisterFactory.build(role_id=role.id, company_id=company.id)

        response = await client.post("/auth/signup", json=user_register.model_dump())

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "Нельзя зарегистрировать пользователя с ролью администратора"

    async def test_register_invalid_email(self, client, company, role, test_user):
        user_register = UserRegisterFactory.build(
            email=TEST_EMAIL,
            company_id=company.id,
            role_id=role.id
        )

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump(),
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    async def test_register_missing_fields(self, client, company, role, test_user):
        user_register = UserRegisterFactory.build(
            email=TEST_EMAIL,
            company_id=company.id,
            role_id=role.id
        )

        response = await client.post(
            "/auth/signup",
            json=user_register.model_dump().pop("email"),
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_me_success(self, client, test_user, user_credentials):
        with patch.object(UserRepository, "get_by_id", return_value=test_user):
            response = await client.post(
                "/auth/login",
                data=user_credentials,
            )
            token = response.json()["access_token"]

            response = await client.get(
                "/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )

            assert response.status_code == status.HTTP_200_OK
