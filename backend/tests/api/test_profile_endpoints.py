from unittest.mock import patch, AsyncMock

from fastapi import status
from httpx import AsyncClient

from app.repositories.user import UserRepository
from app.models.user import User


class TestProfileEndpoints:
    
    async def test_me_success(self, client: AsyncClient, test_user, user_credentials):
        with patch.object(UserRepository, "get_by_id", return_value=test_user):
            
            response = await client.get("/profile/")
            assert response.status_code == status.HTTP_200_OK

    async def test_get_profile_success(self, client: AsyncClient, test_user):
        with patch.object(UserRepository, "get_by_id", return_value=test_user):
            response = await client.get("/profile/")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["email"] == test_user.email
            assert data["first_name"] == test_user.first_name

    async def test_get_profile_not_found(self, client: AsyncClient):
        with patch.object(UserRepository, "get_by_id", return_value=None):
            response = await client.get("/profile/")
            
            assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_update_profile_success(self, client: AsyncClient, test_user):
        payload = {"first_name": "НовоеИмя"}
        
        test_user.first_name = "НовоеИмя"

        with patch.object(UserRepository, "get_by_id", return_value=test_user), \
             patch.object(UserRepository, "update", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = test_user
            
            response = await client.patch("/profile/update", json=payload)
            
            assert response.status_code == status.HTTP_200_OK, response.json()
            assert response.json()["first_name"] == "НовоеИмя"

    async def test_update_profile_empty_data(self, client: AsyncClient, test_user):
        payload = {}
        
        with patch.object(UserRepository, "get_by_id", return_value=test_user), \
             patch.object(UserRepository, "update", new_callable=AsyncMock) as mock_update:
            mock_update.return_value = test_user
            
            response = await client.patch("/profile/update", json=payload)
            
            assert response.status_code == status.HTTP_200_OK
            
            mock_update.assert_called_once()
            args, _ = mock_update.call_args
            assert args[1].model_dump(exclude_unset=True) == {}

    async def test_update_profile_rejects_invalid_email(self, client: AsyncClient):
        response = await client.patch(
            "/profile/update",
            json={"email": "not-an-email"},
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_update_profile_rejects_duplicate_email(self, client: AsyncClient, test_user):
        with patch.object(UserRepository, "get_by_id", return_value=test_user), \
             patch.object(UserRepository, "get_by_email", return_value=test_user):
            response = await client.patch(
                "/profile/update",
                json={"email": "already-used@example.com"},
            )

        assert response.status_code == status.HTTP_409_CONFLICT
