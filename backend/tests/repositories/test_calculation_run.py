from app.repositories.calculation_run import CalculationRunRepository

from tests.factories import (
    CalculationRunCreateFactory,
    CalculationRunFactory,
    ProjectFactory,
    UserFactory,
)


class TestCalculationRepository:
    async def test_get_records_count(
        self,
        calc_run_repo: CalculationRunRepository,
    ):
        result = await calc_run_repo.get_records_count()

        assert result == 0

    async def test_create(
        self, 
        calc_run_repo: CalculationRunRepository,
        test_user: UserFactory,
        project: ProjectFactory
    ):
        project_id = project.id
        user_id = test_user.id
        data = CalculationRunCreateFactory.build(user_id=user_id, project_id=project_id)
        
        await calc_run_repo.create(data)

        assert await calc_run_repo.get_records_count() == 1

    async def test_bulk_create(
        self, 
        calc_run_repo: CalculationRunRepository,
        test_user: UserFactory,
        project: ProjectFactory
    ):
        project_id = project.id
        user_id = test_user.id
        data = CalculationRunCreateFactory.batch(3, user_id=user_id, project_id=project_id)
        
        await calc_run_repo.bulk_create(data)

        assert await calc_run_repo.get_records_count() == 3

    async def test_get_by_id(
        self,
        calc_run_repo: CalculationRunRepository,
        calculation_run: CalculationRunFactory,
    ):
        run_id = calculation_run.id

        result = await calc_run_repo.get_by_id(run_id)

        assert result.id == run_id
