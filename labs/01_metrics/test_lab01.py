import math

import pytest

from clausia.evaluation.ranking import average_precision, bootstrap_ci, graded_ndcg


def test_average_precision_counts_missing_relevant_items():
    # Đúng ở hạng 1 và 3, còn một đoạn liên quan không được trả về: (1/1 + 2/3) / 3
    assert average_precision([True, False, True], 3) == pytest.approx(5 / 9)
    assert average_precision([False, False], 2) == 0
    assert average_precision([], 0) == 0


def test_graded_ndcg_matches_hand_calculation():
    # DCG = (2^1 - 1)/log2(2) + (2^3 - 1)/log2(3); IDCG đổi chỗ hai đoạn.
    expected = (1 + 7 / math.log2(3)) / (7 + 1 / math.log2(3))
    assert graded_ndcg([1, 3], [3, 1, 0], k=2) == pytest.approx(expected)


def test_graded_ndcg_ideal_uses_all_judged_items():
    assert graded_ndcg([3, 2], [2, 3], k=2) == pytest.approx(1)
    # Bỏ sót đoạn điểm 4 thì không thể đạt 1 dù thứ tự trả về đã giảm dần.
    assert graded_ndcg([2, 1], [4, 2, 1], k=2) < 0.5
    assert graded_ndcg([0, 0], [0, 0], k=2) == 0


def test_graded_ndcg_ignores_results_after_k():
    assert graded_ndcg([0, 4], [4, 0], k=1) == 0


def test_bootstrap_is_reproducible_and_contains_mean():
    groups = {f"c{i}": [float(i % 2), float(i % 3 == 0)] for i in range(30)}
    mean, low, high = bootstrap_ci(groups, samples=500, seed=7)
    assert mean == pytest.approx(sum(map(sum, groups.values())) / 60)
    assert low < mean < high
    assert (mean, low, high) == bootstrap_ci(groups, samples=500, seed=7)


def test_bootstrap_resamples_contracts_not_queries():
    # Mọi truy vấn trong một hợp đồng cho cùng kết quả: thực chất chỉ có 10 quan sát.
    clustered = {f"c{i}": [float(i % 2)] * 50 for i in range(10)}
    independent = {f"c{i}": [float(i % 2)] for i in range(500)}
    _, low, high = bootstrap_ci(clustered, seed=1)
    _, low_independent, high_independent = bootstrap_ci(independent, seed=1)
    assert high - low > 3 * (high_independent - low_independent)


def test_bootstrap_weights_queries_not_contracts():
    mean, _, _ = bootstrap_ci({"a": [1.0, 1.0, 1.0], "b": [0.0]}, samples=50)
    assert mean == pytest.approx(0.75)
