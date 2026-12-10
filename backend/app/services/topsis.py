from typing import List

import numpy as np

from app.models.criterion import CriterionType
from app.models.linguistic_evaluation import LinguisticEvaluation
from app.models.calculation_run import CalculationRunStatus
from app.schemas.calculation_result import CalculationResultCreate
from app.schemas.calculation_run import CalculationRunCreate
from app.repositories.project import ProjectRepository
from app.repositories.calculation_result import CalculationResultRepository
from app.repositories.calculation_run import CalculationRunRepository
from app.repositories.alternative import AlternativeRepository


class FuzzyTopsisService:
    def __init__(
        self, 
        project_repo: ProjectRepository, 
        alternative_repo: AlternativeRepository, 
        calc_result_repo: CalculationResultRepository, 
        calc_run_repo: CalculationRunRepository
    ):
        self._project_repo = project_repo
        self._alternative_repo = alternative_repo
        self._calc_run_repo = calc_run_repo
        self._calc_result_repo = calc_result_repo

    def _form_criterion_weights(self, criterion_evaluations: List[LinguisticEvaluation]) -> np.ndarray: 
        weights = [
            [c_eval[0], c_eval[1], c_eval[2]]
            for c_eval in criterion_evaluations
        ]
        return np.array(weights)

    async def _form_decision_matrix(self, alternative_ids: List[int]) -> np.ndarray:
        criterion_evaluations: List[List[float, float, float]] = [
            await self._alternative_repo.get_alternative_criterion_weights(alt_id)
            for alt_id in alternative_ids
        ]
        return np.array(criterion_evaluations)

    async def _form_criteria_types_array(self, project_id: int) -> np.ndarray:
        types = await self._project_repo.get_alternative_criterions_types(project_id)
        return np.array([1 if _type == CriterionType.BENEFIT else -1 for _type in types])

    def _normalize_decision_matrix(
        self,
        decision_matrix: np.ndarray,
        num_crit: int,
        criteria_types: np.ndarray
    ) -> np.ndarray:
        norm_matrix = np.zeros_like(decision_matrix)

        for j in range(num_crit):
            if criteria_types[j] == 1:
                max_c = np.max(decision_matrix[:, j, 2])
                norm_matrix[:, j, 0] = decision_matrix[:, j, 0] / max_c
                norm_matrix[:, j, 1] = decision_matrix[:, j, 1] / max_c
                norm_matrix[:, j, 2] = decision_matrix[:, j, 2] / max_c
            else:
                min_a = np.min(decision_matrix[:, j, 0])
                norm_matrix[:, j, 0] = min_a / decision_matrix[:, j, 2]
                norm_matrix[:, j, 1] = min_a / decision_matrix[:, j, 1]
                norm_matrix[:, j, 2] = min_a / decision_matrix[:, j, 0]

        return norm_matrix

    def _calculate_distance(self, matrix: np.ndarray, target: np.ndarray) -> np.ndarray:
        d = np.sqrt(
            1/3 * (
                np.square(matrix[:, :, 0] - target[:, 0]) +
                np.square(matrix[:, :, 1] - target[:, 1]) +
                np.square(matrix[:, :, 2] - target[:, 2])
            )
        )
        return np.max(d, axis=1)
    
    async def evaluate(self, project_id: int, requester_id: int) -> List[dict]:
        criterion_evaluations = await self._project_repo.get_criterion_weights(project_id)

        weights = self._form_criterion_weights(criterion_evaluations)

        alternative_ids = await self._project_repo.get_project_alternatives_ids(project_id)
        
        decision_matrix = await self._form_decision_matrix(alternative_ids)

        criteria_types = await self._form_criteria_types_array(project_id)

        _, num_crit, _ = decision_matrix.shape

        norm_matrix = self._normalize_decision_matrix(decision_matrix, num_crit, criteria_types)

        weighted_matrix = norm_matrix * weights

        fpis = np.max(weighted_matrix, axis=0)
        fnis = np.min(weighted_matrix, axis=0)

        d_plus = self._calculate_distance(weighted_matrix, fpis)
        d_minus = self._calculate_distance(weighted_matrix, fnis)

        closeness_coefficients = d_minus / (d_plus + d_minus)

        ranking = np.argsort(closeness_coefficients)[::-1]

        data = CalculationRunCreate(project_id=project_id, user_id=requester_id, status=CalculationRunStatus.COMPLETE)

        created_run = await self._calc_run_repo.create(data)

        run_id = created_run.id

        calc_results = [
            {
                "run_id": run_id,
                "alternative_id": alternative_ids[index],
                "cc_score": closeness_coefficients[index],
                "d_minus": d_minus[index],
                "d_plus": d_plus[index],
                "rank": np.where(index == ranking)[0][0] + 1,
            }
            for index in ranking
        ]

        data_list = [CalculationResultCreate(**result) for result in calc_results]

        await self._calc_result_repo.bulk_create(data_list)

        return calc_results
