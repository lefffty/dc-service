from typing import List

from app.repositories.calculation_result import CalculationResultRepository

from tests.factories import CalculationResultCreateFactory, ProjectFactory, AlternativeFactory


class TestCalculationResultRepository:
    async def test_create(
        self,
        calc_result_repo: CalculationResultRepository,
        project: ProjectFactory,
        alternatives: List[AlternativeFactory],
    ):
        data = CalculationResultCreateFactory.build(project_id=project.id, alternative_id=alternatives[0].id)
        await calc_result_repo.create(data)
        assert await calc_result_repo.get_records_count() == 1

    async def test_bulk_create(
        self, 
        calc_result_repo: CalculationResultRepository, 
        project: ProjectFactory, 
        alternatives: List[AlternativeFactory],
    ):
        data_list = CalculationResultCreateFactory.batch(
            size=3,
            project_id=project.id,
            alternative_id=alternatives[0].id,
        )

        result = await calc_result_repo.bulk_create(data_list)

        assert len(result) == 3
        assert await calc_result_repo.get_records_count() == 3
    