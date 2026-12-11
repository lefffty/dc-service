from app.repositories.user import UserRepository

from tests.factories import UserFactory, UserUpdateFactory


class TestUserRepository:
    async def test_get_by_email_returns_none_if_such_user_does_not_exist(self, user_repo):
        email = "some_invalid_email"
        result = await user_repo.get_by_email(email)

        assert result is None

    async def test_get_by_email_returns_user_if_user_exists(self, db_session, user_repo):
        user = UserFactory()
        db_session.add_all([user])
        await db_session.commit()

        result = await user_repo.get_by_email(user.email)

        assert result is not None
        assert result.email == user.email

    async def test_create_user(self, user_repo):
        user = UserFactory()
        await user_repo.create(user)

        result = await user_repo.get_by_email(user.email)
        assert result is not None
        assert result.email == user.email

    async def test_get_count(self, user_repo):
        user = UserFactory()
        await user_repo.create(user)

        result = await user_repo.get_count()
        assert result == 1

    async def test_update_success(
        self, 
        user_repo: UserRepository, 
        db_session
    ):
        user = UserFactory(first_name="OldName", email="old@example.com")
        db_session.add(user)
        await db_session.commit()
        
        data = UserUpdateFactory.build(first_name="NewName", email="new@example.com")
        
        updated_user = await user_repo.update(user.id, data)
        
        assert updated_user is not None
        assert updated_user.id == user.id
        assert updated_user.first_name == "NewName"
        assert updated_user.email == "new@example.com"
        
        await db_session.refresh(user)
        assert user.first_name == "NewName"
        assert user.email == "new@example.com"

    async def test_update_returns_none_if_user_not_found(
        self, 
        user_repo: UserRepository
    ):
        data = UserUpdateFactory.build(first_name="NewName")
        
        result = await user_repo.update(9999, data)
        
        assert result is None

    async def test_update_returns_existing_user_if_data_is_empty(
        self, 
        user_repo: UserRepository, 
        db_session
    ):
        user = UserFactory(first_name="InitialName")
        db_session.add(user)
        await db_session.commit()
        
        data = UserUpdateFactory.build(
            first_name=None,
            last_name=None,
            middle_name=None,
            email=None,
        )
        
        result = await user_repo.update(user.id, data)
        
        assert result is not None
        assert result.id == user.id
        assert result.first_name == "InitialName"

    async def test_update_ignores_none_values(
        self, 
        user_repo: UserRepository, 
        db_session
    ):
        user = UserFactory(first_name="John", middle_name="Doe", last_name="Smith")
        db_session.add(user)
        await db_session.commit()
        
        data = UserUpdateFactory.build(last_name="Johnson", middle_name=None)
        
        updated_user = await user_repo.update(user.id, data)
        
        assert updated_user is not None
        assert updated_user.last_name == "Johnson"
        assert updated_user.middle_name == "Doe"  
    