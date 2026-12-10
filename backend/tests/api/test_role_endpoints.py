from fastapi import status

from app.models.role import Role


class TestRoleEndpoints:
    async def test_get_roles_success(self, client, roles):
        response = await client.get("/role/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert "name" in data[0]

    async def test_get_role_success(self, client, role):
        response = await client.get(f"/role/{role.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == role.id
        assert data["name"] == role.name

    async def test_get_role_not_found(self, client):
        response = await client.get("/role/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_create_role_success(self, client):
        payload = {"name": "moderator"}
        
        response = await client.post("/role/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["name"] == "moderator"

    async def test_create_role_conflict(self, client, role):
        payload = {"name": role.name}
        
        response = await client.post("/role/", json=payload)
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Роль с таким названием уже существует"

    async def test_update_role_success(self, client, role):
        payload = {"name": "super_admin"}
        
        response = await client.patch(f"/role/{role.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "super_admin"

    async def test_update_role_not_found(self, client):
        payload = {"name": "new_name"}
        
        response = await client.patch("/role/9999", json=payload)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Роли не существует"

    async def test_delete_role_success(self, client, role, db_session):
        response = await client.delete(f"/role/{role.id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        assert await db_session.get(Role, role.id) is None

    async def test_delete_role_not_found(self, client):
        response = await client.delete("/role/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Роли не существует"

    async def test_delete_role_conflict_has_users(self, client, role, users):
        response = await client.delete(f"/role/{role.id}")
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Нельзя удалить роль, для которой назначены пользователи"
