from fastapi import status

from app.models.role import Role


class TestRoleEndpoints:
    async def test_get_roles_success(self, client, roles):
        response = await client.get("/role/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        assert set(data[0]) == {"id", "name", "slug"}

    async def test_get_role_success(self, client, role):
        response = await client.get(f"/role/{role.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == role.id
        assert data["name"] == role.name
        assert data["slug"] == "admin"

    async def test_get_role_not_found(self, client):
        response = await client.get("/role/9999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    async def test_create_role_success(self, client):
        payload = {"name": "Модератор", "slug": "moderator"}
        
        response = await client.post("/role/", json=payload)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["name"] == "Модератор"
        assert response.json()["slug"] == "moderator"

    async def test_create_role_conflict(self, client, role):
        payload = {"name": role.name, "slug": "different-slug"}
        
        response = await client.post("/role/", json=payload)
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Роль с таким названием уже существует"

    async def test_create_role_conflict_slug(self, client):
        payload = {"name": "Аналитик", "slug": "analyst"}
        await client.post("/role/", json=payload)

        response = await client.post("/role/", json={"name": "Специалист", "slug": "analyst"})

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Роль с такой меткой уже существует"

    async def test_update_role_success(self, client, role):
        payload = {"name": "Суперадминистратор", "slug": "super-admin"}
        
        response = await client.patch(f"/role/{role.id}", json=payload)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Суперадминистратор"
        assert response.json()["slug"] == "super-admin"

    async def test_update_role_rejects_duplicate_slug(self, client, role, roles):
        response = await client.patch(
            f"/role/{role.id}",
            json={"slug": roles[0].slug},
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"] == "Роль с такой меткой уже существует"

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
