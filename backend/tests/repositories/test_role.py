from typing import List
from unittest.mock import AsyncMock, patch

from app.repositories.role import RoleRepository
from app.models.role import Role
from app.schemas.role import RoleUpdate

from tests.factories import (
    UserFactory,
    RoleFactory,
    RoleCreateFactory,
    RoleUpdateFactory,
)


class TestRoleRepository:
    async def test_count(
        self, 
        role_repo: RoleRepository, 
        roles: List[RoleFactory]
    ):
        result = await role_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        role_repo: RoleRepository, 
        roles: List[Role]
    ):
        role_id = roles[0].id
        instance = await role_repo.get_by_id(role_id)
        
        assert instance
        assert instance.id == role_id

    async def test_get_by_id_returns_none(self, role_repo: RoleRepository):
        role_id = 9999
        instance = await role_repo.get_by_id(role_id)
        
        assert not instance 

    async def test_get_by_name_returns_instance(
        self,
        role_repo: RoleRepository,
        roles: List[Role]
    ):
        target_role = roles[0]
        instance = await role_repo.get_by_name(target_role.name)
        
        assert instance
        assert instance.id == target_role.id

    async def test_get_by_name_returns_none(self, role_repo: RoleRepository):
        instance = await role_repo.get_by_name("invalid_role_name")
        assert not instance

    async def test_get_by_slug_returns_instance(self, role_repo: RoleRepository, roles: List[Role]):
        target_role = roles[0]

        instance = await role_repo.get_by_slug(target_role.slug)

        assert instance
        assert instance.id == target_role.id

    async def test_create(self, role_repo: RoleRepository):
        data = RoleCreateFactory.build()
        role = await role_repo.create(data)
        
        assert role
        assert role.name == data.name
        assert role.slug == data.slug
        assert await role_repo.count() == 1

    async def test_update(
        self,
        role_repo: RoleRepository,
        roles: List[RoleFactory]
    ):
        role_id = roles[0].id
        data = RoleUpdateFactory.build(name="superadmin", slug="super-admin")
        
        updated_role = await role_repo.update(role_id, data)
        
        assert updated_role
        assert updated_role.id == role_id
        assert updated_role.name == "superadmin"
        assert updated_role.slug == "super-admin"

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        role_repo: RoleRepository, 
        roles: List[RoleFactory]
    ):
        role_id = roles[0].id
        data = RoleUpdate()

        with patch.object(
            role_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await role_repo.update(role_id, data)
            
        mock_get_by_id.assert_called_once_with(role_id)
        assert not result

    async def test_delete_returns_true_if_role_exists(
        self, 
        role_repo: RoleRepository, 
        roles: List[RoleFactory],
    ):
        role_id = roles[0].id

        result = await role_repo.delete(role_id)
        
        assert result
        assert not await role_repo.get_by_id(role_id)

    async def test_delete_returns_false_if_role_does_not_exist(
        self,
        role_repo: RoleRepository
    ):
        role_id = 9999

        result = await role_repo.delete(role_id)
        
        assert not result

    async def test_list(
        self,
        role_repo: RoleRepository,
        roles: List[RoleFactory]
    ):
        result = await role_repo.list(limit=10, offset=0)

        assert len(result) == 3
        assert all(isinstance(role, Role) for role in result)

    async def test_get_admin_id(
        self,
        role_repo: RoleRepository,
        role: Role
    ):
        role.name = "Platform administrator"
        await role_repo._db.commit()

        result = await role_repo.get_admin_id()

        assert role.id == result

    async def test_has_users(
            self,
            role_repo: RoleRepository,
            role: RoleFactory,
            users: List[UserFactory],
    ):
        result = await role_repo.has_users(role.id)

        assert result
