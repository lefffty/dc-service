from typing import List

from app.repositories.calculation_result import CalculationResultRepository

from tests.factories import (
    CalculationResultCreateFactory, 
    CalculationResultFactory,
    CalculationRunFactory,
    AlternativeFactory, 
    ProjectFactory, 
)


class TestCalculationResultRepository:
    async def test_create(
        self,
        calc_result_repo: CalculationResultRepository,
        calculation_run: CalculationRunFactory,
        project: ProjectFactory,
        alternatives: List[AlternativeFactory],
    ):
        data = CalculationResultCreateFactory.build(run_id=calculation_run.id, alternative_id=alternatives[0].id)
        await calc_result_repo.create(data)
        assert await calc_result_repo.get_records_count() == 1

    async def test_bulk_create(
        self, 
        calc_result_repo: CalculationResultRepository, 
        calculation_run: CalculationRunFactory,
        alternatives: List[AlternativeFactory],
    ):
        data_list = CalculationResultCreateFactory.batch(
            size=3,
            run_id=calculation_run.id,
            alternative_id=alternatives[0].id,
        )

        result = await calc_result_repo.bulk_create(data_list)

        assert len(result) == 3
        assert await calc_result_repo.get_records_count() == 3

    async def test_get_by_run_id(
        self,
        calc_result_repo: CalculationResultRepository, 
        calculation_run: CalculationRunFactory,
        calculation_results: List[CalculationResultFactory],
    ):
        run_id = calculation_run.id

        result = await calc_result_repo.get_by_run_id(run_id)

        assert len(result) == 3

    async def test_get_by_run_id_and_alternative_ids(
        self,
        calc_result_repo: CalculationResultRepository, 
        calculation_run: CalculationRunFactory,
        alternatives: List[AlternativeFactory],
        calculation_results: List[CalculationResultFactory],
    ):
        run_id = calculation_run.id
        alternative_ids = [alternatives[0].id, alternatives[1].id]

        result = await calc_result_repo.get_by_run_id_and_alternative_ids(run_id, alternative_ids)

        assert len(result) == 2
