from typing import List
from unittest.mock import AsyncMock, patch

from app.repositories.company import CompanyRepository
from app.models.company import Company
from app.schemas.company import CompanyUpdate

from tests.factories import (
    CompanyFactory,
    CompanyCreateFactory,
    CompanyUpdateFactory,
)


class TestCompanyRepository:
    async def test_count(
        self, 
        company_repo: CompanyRepository, 
        companies: List[CompanyFactory]
    ):
        result = await company_repo.count()
        assert result == 3

    async def test_get_by_id_returns_instance(
        self, 
        company_repo: CompanyRepository, 
        companies: List[Company]
    ):
        company_id = companies[0].id
        instance = await company_repo.get_by_id(company_id)
        
        assert instance
        assert instance.id == company_id

    async def test_get_by_id_returns_none(self, company_repo: CompanyRepository):
        company_id = 9999
        instance = await company_repo.get_by_id(company_id)
        
        assert not instance 

    async def test_create(self, company_repo: CompanyRepository):
        data = CompanyCreateFactory.build()
        company = await company_repo.create(data)
        
        assert company
        assert company.name == data.name
        assert await company_repo.count() == 1

    async def test_update(
        self,
        company_repo: CompanyRepository,
        companies: List[CompanyFactory]
    ):
        company_id = companies[0].id
        data = CompanyUpdateFactory.build(name="Новая компания")
        
        updated_company = await company_repo.update(company_id, data)
        
        assert updated_company
        assert updated_company.id == company_id
        assert updated_company.name == "Новая компания"

    async def test_does_not_update_if_data_was_not_provided(
        self, 
        company_repo: CompanyRepository, 
        companies: List[CompanyFactory]
    ):
        company_id = companies[0].id
        data = CompanyUpdate()

        with patch.object(
            company_repo,
            "get_by_id",
            new=AsyncMock(return_value=None)
        ) as mock_get_by_id:
            result = await company_repo.update(company_id, data)
            
        mock_get_by_id.assert_called_once_with(company_id)
        assert not result

    async def test_delete_returns_true_if_company_exists(
        self, 
        company_repo: CompanyRepository, 
        companies: List[CompanyFactory],
    ):
        company_id = companies[0].id

        result = await company_repo.delete(company_id)
        
        assert result
        assert not await company_repo.get_by_id(company_id)

    async def test_delete_returns_false_if_company_does_not_exist(
        self,
        company_repo: CompanyRepository
    ):
        company_id = 9999

        result = await company_repo.delete(company_id)
        
        assert not result

    async def test_list(
        self,
        company_repo: CompanyRepository,
        companies: List[CompanyFactory]
    ):
        result = await company_repo.list(limit=10, offset=0)

        assert len(result) == 3
        assert all(isinstance(company, Company) for company in result)

    async def test_get_by_name(self, company_repo: CompanyRepository, company):
        name = company.name

        result = await company_repo.get_by_name(name)

        assert company.id == result.id

    async def test_has_projects(self, company_repo: CompanyRepository, company, projects):
        company_id = company.id
        
        result = await company_repo.has_projects(company_id)

        assert result

    async def test_has_users(self, company_repo: CompanyRepository, company, users):
        company_id = company.id

        result = await company_repo.has_users(company_id)

        assert result
