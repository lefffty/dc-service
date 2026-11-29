from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker, SubFactory

from app.models import User

from tests.factories.company import CompanyFactory
from tests.factories.role import RoleFactory


class UserFactory(SQLAlchemyModelFactory):
    class Meta:
        model = User

    first_name = Faker("first_name")
    middle_name = Faker("name")
    last_name = Faker("last_name")
    email = Faker("email")
    password = Faker("word")
    created_at = Faker("date_time")
    updated_at = Faker("date_time")
    role = SubFactory(RoleFactory)
    company = SubFactory(CompanyFactory)
