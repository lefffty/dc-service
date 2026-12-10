from typing import List
from unittest.mock import AsyncMock, patch, Mock

import numpy as np
import pytest

from app.services.topsis import FuzzyTopsisService
from app.repositories.project import ProjectRepository
from app.repositories.alternative import AlternativeRepository

from tests.factories import (
    ProjectFactory,
    AlternativeFactory,
    ProjectAlternativeFactory,
    AlternativeCriterionFactory, 
    ProjectCriterionEvaluationFactory,
)


class TestFuzzyTopsisService:
    async def test_form_criterion_weights(
        self,
        topsis_service: FuzzyTopsisService,
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory],
        project: ProjectFactory,
        alternative_repo: AlternativeRepository,
        project_repo: ProjectRepository,
    ):
        project_id = project.id
        criterion_evaluations = await project_repo.get_criterion_weights(project_id)

        result = topsis_service._form_criterion_weights(criterion_evaluations)
        expected_result = np.array([
            [1.0, 2.0, 3.0],
            [1.0, 2.0, 3.0],
            [1.0, 2.0, 3.0],
        ])

        assert np.array_equal(result, expected_result)

    async def test_form_criterion_weights_empty(self, topsis_service: FuzzyTopsisService):
        result = topsis_service._form_criterion_weights([])
        expected_result = np.array([])

        assert np.array_equal(result, expected_result)

    async def test_form_decision_matrix(
        self,
        topsis_service: FuzzyTopsisService, 
        project: ProjectFactory,
        project_repo: ProjectRepository,
        project_alternatives: List[ProjectAlternativeFactory],
        project_criterion_evaluations: List[AlternativeCriterionFactory],
        alternative_criterion: List[AlternativeCriterionFactory],
    ):
        project_id = project.id
        alternative_ids = await project_repo.get_project_alternatives_ids(project_id)

        result = await topsis_service._form_decision_matrix(alternative_ids)
        expected_result = np.array([
            [[1.0, 2.0, 3.0], [1.5, 2.5, 3.5], [2.0, 3.0, 4.0]],
            [[2.0, 3.0, 4.0], [2.5, 3.5, 4.5], [3.0, 4.0, 5.0]],
            [[3.0, 4.0, 5.0], [3.5, 4.5, 5.5], [4.0, 5.0, 6.0]],
        ])
        
        assert np.array_equal(result, expected_result)

    async def test_form_decision_matrix_empty(self, topsis_service: FuzzyTopsisService):
        result = await topsis_service._form_decision_matrix([])
        expected_result = np.array([])

        assert np.array_equal(result, expected_result)

    async def test_form_criteria_types_array(
        self,
        topsis_service: FuzzyTopsisService,
        project: ProjectFactory,
        project_repo: ProjectRepository,
        alternative_criterion: List[AlternativeCriterionFactory],
    ):
        project_id = project.id
        result = await topsis_service._form_criteria_types_array(project_id)
        expected_result = np.array([-1, -1, -1])

        assert np.array_equal(result, expected_result)

    async def test_form_criteria_types_array_empty(self, topsis_service: FuzzyTopsisService):
        result = await topsis_service._form_criteria_types_array(project_id=999)
        expected_result = np.array([])

        assert np.array_equal(result, expected_result)

    def test_normalize_decision_matrix(
        self,
        topsis_service: FuzzyTopsisService, 
    ):
        matrix = np.array([
            [[1.0, 2.0, 3.0]],
            [[1.0, 2.0, 3.0]],
            [[1.0, 2.0, 3.0]],
        ])

        result = topsis_service._normalize_decision_matrix(matrix, num_crit=1, criteria_types=np.array([-1]))

        expected_result = np.array([
            [[1 / 3, 1 / 2, 1.0]],
            [[1 / 3, 1 / 2, 1.0]],
            [[1 / 3, 1 / 2, 1.0]],
        ])

        assert np.allclose(result, expected_result, rtol=1e-9)

    def test_output_shape_and_dtype(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[1.0, 2.0, 3.0]],
            [[4.0, 5.0, 6.0]],
        ])
        result = topsis_service._normalize_decision_matrix(matrix, num_crit=1, criteria_types=np.array([1]))

        assert result.shape == matrix.shape
        assert result.dtype == matrix.dtype

    def test_benefit_max_upper_becomes_one(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[1.0, 2.0, 3.0]],
            [[2.0, 3.0, 4.0]],
            [[3.0, 4.0, 6.0]],
        ])
        result = topsis_service._normalize_decision_matrix(matrix, num_crit=1, criteria_types=np.array([1]))
        assert result[2, 0, 2] == pytest.approx(1.0)

    @pytest.mark.parametrize(
        "matrix, criteria_types, num_crit, expected",
        [
            pytest.param(
                np.array([
                    [[1.0, 2.0, 3.0]],
                    [[2.0, 3.0, 4.0]],
                    [[3.0, 4.0, 6.0]],
                ]),
                np.array([1]), 1,
                np.array([
                    [[1 / 6, 2 / 6, 3 / 6]],
                    [[2 / 6, 3 / 6, 4 / 6]],
                    [[3 / 6, 4 / 6, 6 / 6]],
                ]),
                id="benefit_single",
            ),
            pytest.param(
                np.array([
                    [[1.0, 2.0, 3.0], [10.0, 20.0, 30.0]],
                    [[4.0, 5.0, 6.0], [40.0, 50.0, 60.0]],
                ]),
                np.array([1, -1]), 2,
                np.array([
                    [[1 / 6, 2 / 6, 3 / 6], [10 / 30, 10 / 20, 10 / 10]],
                    [[4 / 6, 5 / 6, 6 / 6], [10 / 60, 10 / 50, 10 / 40]],
                ]),
                id="mixed_criteria",
            ),
        ],
    )
    def test_parametrized(self, topsis_service: FuzzyTopsisService, matrix, criteria_types, num_crit, expected):
        result = topsis_service._normalize_decision_matrix(matrix, num_crit, criteria_types)
        np.testing.assert_allclose(result, expected, rtol=1e-9)

    def test_cost_values_within_unit_interval(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[1.0, 2.0, 3.0]],
            [[4.0, 5.0, 6.0]],
            [[7.0, 8.0, 9.0]],
        ])
        result = topsis_service._normalize_decision_matrix(matrix, num_crit=1, criteria_types=np.array([-1]))

        assert result.max() <= 1.0 + 1e-9, (
            f"cost-нормировка > 1: max={result.max():.3f}. "
            f"Скорее всего `min_a = np.max(...)` должно быть `np.min(...)`."
        )

    def test_cost_best_alternative_normalized_to_one(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[1.0, 2.0, 3.0]],
            [[4.0, 5.0, 6.0]],
            [[7.0, 8.0, 9.0]],
        ])
        result = topsis_service._normalize_decision_matrix(matrix, num_crit=1, criteria_types=np.array([-1]))
        assert result[0, 0, 2] == pytest.approx(1.0)

    def test_output_shape_single_alternative(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([[[1.0, 2.0, 3.0]]])        # (1, 1, 3)
        target = np.array([[0.0, 0.0, 0.0]])          # (1, 3)

        result = topsis_service._calculate_distance(matrix, target)

        assert isinstance(result, np.ndarray)
        assert result.shape == (1,)
        assert result.ndim == 1

    def test_output_shape_many(self, topsis_service: FuzzyTopsisService):
        rng = np.random.default_rng(0)
        matrix = rng.random((4, 5, 3))
        target = rng.random((5, 3))

        result = topsis_service._calculate_distance(matrix, target)

        assert result.shape == (4,)
        assert result.ndim == 1

    def test_identical_matrix_and_target_gives_zeros(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]],
            [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]],
        ])
        target = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])

        result = topsis_service._calculate_distance(matrix, target)

        np.testing.assert_allclose(result, [0.0, 0.0], atol=1e-12)

    def test_unit_shift_on_all_components_gives_one(self, topsis_service: FuzzyTopsisService):
        # diff = (1, 1, 1) → sqrt(1/3 · 3) = 1.0
        matrix = np.array([[[1.0, 1.0, 1.0]]])
        target = np.array([[0.0, 0.0, 0.0]])

        result = topsis_service._calculate_distance(matrix, target)

        np.testing.assert_allclose(result, [1.0])

    def test_pythagoras_like(self, topsis_service: FuzzyTopsisService):
        # diff = (3, 4, 0) → sqrt(1/3 · 25) = 5/√3
        matrix = np.array([[[3.0, 4.0, 0.0]]])
        target = np.array([[0.0, 0.0, 0.0]])

        result = topsis_service._calculate_distance(matrix, target)

        np.testing.assert_allclose(result, [5.0 / np.sqrt(3)])

    def test_takes_max_not_mean(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([[
            [0.0, 0.0, 0.0],   # d = 0
            [1.0, 1.0, 1.0],   # d = 1
            [2.0, 2.0, 2.0],   # d = 2
        ]])
        target = np.array([[0.0, 0.0, 0.0]] * 3)

        result = topsis_service._calculate_distance(matrix, target)

        np.testing.assert_allclose(result, [2.0])
        assert result[0] != pytest.approx(1.0)

    def test_criteria_are_independent_across_alternatives(self, topsis_service: FuzzyTopsisService):
        matrix = np.array([
            [[0.0, 0.0, 0.0]],   # 0
            [[1.0, 0.0, 0.0]],   # 1/√3
            [[1.0, 1.0, 1.0]],   # 1
            [[2.0, 0.0, 0.0]],   # 2/√3
        ])
        target = np.array([[0.0, 0.0, 0.0]])

        result = topsis_service._calculate_distance(matrix, target)

        expected = np.array([
            0.0,
            1.0 / np.sqrt(3),
            1.0,
            2.0 / np.sqrt(3),
        ])
        np.testing.assert_allclose(result, expected)

    def test_matches_naive_reference_on_random_data(self, topsis_service: FuzzyTopsisService):
        rng = np.random.default_rng(seed=42)
        n_alt, n_crit = 7, 4
        matrix = rng.random((n_alt, n_crit, 3))
        target = rng.random((n_crit, 3))

        result = topsis_service._calculate_distance(matrix, target)

        ref = np.zeros((n_alt, n_crit))
        for m in range(n_alt):
            for j in range(n_crit):
                s = sum((matrix[m, j, k] - target[j, k]) ** 2 for k in range(3))
                ref[m, j] = np.sqrt(s / 3)
        expected = ref.max(axis=1)

        np.testing.assert_allclose(result, expected, rtol=1e-12)

    def test_non_negative(self, topsis_service: FuzzyTopsisService):
        rng = np.random.default_rng(1)
        matrix = rng.normal(size=(5, 3, 3))
        target = rng.normal(size=(3, 3))

        result = topsis_service._calculate_distance(matrix, target)

        assert np.all(result >= 0.0)

    @pytest.mark.parametrize(
        "matrix, target, expected",
        [
            pytest.param(
                np.array([[[0.0, 0.0, 0.0]]]),
                np.array([[0.0, 0.0, 0.0]]),
                [0.0],
                id="zero_distance",
            ),
            pytest.param(
                np.array([[[1.0, 1.0, 1.0]]]),
                np.array([[0.0, 0.0, 0.0]]),
                [1.0],
                id="unit_diagonal",
            ),
            pytest.param(
                np.array([[[3.0, 4.0, 0.0]]]),
                np.array([[0.0, 0.0, 0.0]]),
                [5.0 / np.sqrt(3)],
                id="345_triangle",
            ),
            pytest.param(
                np.array([[[1.0, 0.0, 0.0]], [[2.0, 0.0, 0.0]]]),
                np.array([[0.0, 0.0, 0.0]]),
                [1.0 / np.sqrt(3), 2.0 / np.sqrt(3)],
                id="two_alternatives",
            ),
        ],
    )
    def test_known_values(self, topsis_service: FuzzyTopsisService, matrix, target, expected):
        result = topsis_service._calculate_distance(matrix, target)
        np.testing.assert_allclose(result, expected)

    @pytest.mark.asyncio
    async def test_returns_one_entry_per_alternative(
        self,
        topsis_service: FuzzyTopsisService,
        project: ProjectFactory,
        project_alternatives: List[AlternativeFactory],
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory],
        alternative_criterion: AlternativeCriterionFactory,
        test_user,
    ):
        requester_id = test_user.id
        result = await topsis_service.evaluate(project_id=project.id, requester_id=requester_id)

        assert isinstance(result, list)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_ranks_are_permutation(
        self,
        topsis_service: FuzzyTopsisService,
        project: ProjectFactory,
        project_alternatives: List[AlternativeFactory],
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory],
        alternative_criterion: AlternativeCriterionFactory,
        test_user,
    ):
        requester_id = test_user.id
        result = await topsis_service.evaluate(project_id=project.id, requester_id=requester_id)
        ranks = sorted(r["rank"] for r in result)
        assert ranks == list(range(1, len(result) + 1))

    @pytest.mark.asyncio
    async def test_result_sorted_by_rank_ascending(
        self,
        topsis_service: FuzzyTopsisService,
        project: ProjectFactory,
        project_alternatives: List[AlternativeFactory],
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory],
        alternative_criterion: AlternativeCriterionFactory,
        test_user,
    ):
        requester_id = test_user.id
        result = await topsis_service.evaluate(project_id=project.id, requester_id=requester_id)
        assert [r["rank"] for r in result] == list(range(1, len(result) + 1))

    @pytest.mark.asyncio
    async def test_coefficients_in_unit_interval(
        self,
        topsis_service: FuzzyTopsisService,
        project: ProjectFactory,
        project_alternatives: List[AlternativeFactory],
        project_criterion_evaluations: List[ProjectCriterionEvaluationFactory],
        alternative_criterion: AlternativeCriterionFactory,
        test_user,
    ):
        requester_id = test_user.id
        result = await topsis_service.evaluate(project_id=project.id, requester_id=requester_id)

        for r in result:
            coeff = r["cc_score"]
            assert not np.isnan(coeff), (
                "closeness == NaN. Скорее всего decision_matrix неполная — "
                "фикстура alternative_criterion создаёт лишь по одной записи на alternative."
            )
            assert 0.0 <= coeff <= 1.0
    

class TestEvaluateRanking:
    @staticmethod
    def _patch_evaluate(topsis_service: FuzzyTopsisService, *, alt_ids, weights, criteria_types, matrix):
        return (
            patch.object(
                topsis_service._project_repo, "get_criterion_weights",
                new=AsyncMock(return_value=[]),
            ),
            patch.object(
                topsis_service._project_repo, "get_project_alternatives_ids",
                new=AsyncMock(return_value=alt_ids),
            ),
            patch.object(topsis_service, "_form_criterion_weights", return_value=weights),
            patch.object(topsis_service, "_form_decision_matrix", return_value=matrix),
            patch.object(topsis_service, "_form_criteria_types_array", return_value=criteria_types),
        )

    @pytest.mark.asyncio
    async def test_ranks_alternatives_by_closeness_cost_criteria(self, topsis_service: FuzzyTopsisService, test_user):
        alt_ids = [10, 20, 30]
        weights = np.array([[0.5], [0.5]])     
        criteria_types = np.array([-1, -1])
        matrix = np.array([
            [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]],
            [[2.0, 2.0, 2.0], [2.0, 2.0, 2.0]],
            [[3.0, 3.0, 3.0], [3.0, 3.0, 3.0]],
        ])

        requester_id = test_user.id

        def _mock_calc_run():
            obj = Mock()
            obj.id = 1
            return obj

        with (
            patch.object(topsis_service._project_repo, "get_criterion_weights",
                         new=AsyncMock(return_value=[])),
            patch.object(topsis_service._project_repo, "get_project_alternatives_ids",
                         new=AsyncMock(return_value=alt_ids)),
            patch.object(topsis_service, "_form_criterion_weights", return_value=weights),
            patch.object(topsis_service, "_form_decision_matrix", return_value=matrix),
            patch.object(topsis_service, "_form_criteria_types_array", return_value=criteria_types),
            patch.object(topsis_service._calc_result_repo, "bulk_create", new=AsyncMock(return_value=[])),
            patch.object(topsis_service._calc_run_repo, "create", new=AsyncMock(return_value=_mock_calc_run()))
        ):
            result = await topsis_service.evaluate(project_id=42, requester_id=requester_id)

        assert [r["alternative_id"] for r in result] == [10, 20, 30]
        assert [r["rank"] for r in result] == [1, 2, 3]

        np.testing.assert_allclose(
            [r["cc_score"] for r in result], [1.0, 0.25, 0.0]
        )

        for r in result:
            assert r["d_plus"] >= 0
            assert r["d_minus"] >= 0
            assert r["cc_score"] == pytest.approx(
                r["d_minus"] / (r["d_plus"] + r["d_minus"])
            )

    @pytest.mark.asyncio
    async def test_ranks_with_mixed_criteria_types(self, topsis_service: FuzzyTopsisService, test_user):
        alt_ids = [10, 20, 30]
        weights = np.array([[0.5], [0.5]])
        criteria_types = np.array([1, -1])
        matrix = np.array([
            [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]],
            [[3.0, 3.0, 3.0], [1.0, 1.0, 1.0]],
            [[1.0, 1.0, 1.0], [3.0, 3.0, 3.0]],
        ])

        requester_id = test_user.id

        def _mock_calc_run():
            obj = Mock()
            obj.id = 1
            return obj

        with (
            patch.object(topsis_service._project_repo, "get_criterion_weights",
                         new=AsyncMock(return_value=[])),
            patch.object(topsis_service._project_repo, "get_project_alternatives_ids",
                         new=AsyncMock(return_value=alt_ids)),
            patch.object(topsis_service, "_form_criterion_weights", return_value=weights),
            patch.object(topsis_service, "_form_decision_matrix", return_value=matrix),
            patch.object(topsis_service, "_form_criteria_types_array", return_value=criteria_types),
            patch.object(topsis_service._calc_result_repo, "bulk_create", new=AsyncMock(return_value=[])),
            patch.object(topsis_service._calc_run_repo, "create", new=AsyncMock(return_value=_mock_calc_run()))
        ):
            result = await topsis_service.evaluate(project_id=1, requester_id=requester_id)

        assert [r["alternative_id"] for r in result] == [20, 10, 30]
        coeffs = [r["cc_score"] for r in result]
        assert coeffs[0] > coeffs[1] > coeffs[2]

    @pytest.mark.asyncio
    async def test_result_structure_and_invariants(self, topsis_service: FuzzyTopsisService, test_user):
        rng = np.random.default_rng(0)
        n_alt, n_crit = 4, 3
        alt_ids = list(range(100, 100 + n_alt))
        weights = rng.random((n_crit, 1))
        criteria_types = np.array([1, -1, 1])
        matrix = rng.random((n_alt, n_crit, 3)) + 0.1

        requester_id = test_user.id

        def _mock_calc_run():
            obj = Mock()
            obj.id = 1
            return obj

        with (
            patch.object(topsis_service._project_repo, "get_criterion_weights",
                         new=AsyncMock(return_value=[])),
            patch.object(topsis_service._project_repo, "get_project_alternatives_ids",
                         new=AsyncMock(return_value=alt_ids)),
            patch.object(topsis_service, "_form_criterion_weights", return_value=weights),
            patch.object(topsis_service, "_form_decision_matrix", return_value=matrix),
            patch.object(topsis_service, "_form_criteria_types_array", return_value=criteria_types),
            patch.object(topsis_service._calc_result_repo, "bulk_create", new=AsyncMock(return_value=[])),
            patch.object(topsis_service._calc_run_repo, "create", new=AsyncMock(return_value=_mock_calc_run()))
        ):
            result = await topsis_service.evaluate(project_id=7, requester_id=requester_id)

        assert len(result) == n_alt

        required = {"alternative_id", "run_id", "cc_score",
                    "rank", "d_plus", "d_minus"}
        for r in result:
            assert set(r.keys()) == required

        assert [r["rank"] for r in result] == list(range(1, n_alt + 1))

        coeffs = [r["cc_score"] for r in result]
        assert coeffs == sorted(coeffs, reverse=True)
        assert all(0.0 <= c <= 1.0 for c in coeffs)

        assert {r["alternative_id"] for r in result} == set(alt_ids)
