from part2 import compute_result, get_least_common_3


def test_can_get_three_least_common():
    parts = [1, 2, 3, 4, 5, 1, 2, 3, 4, 2, 3, 4, 5, 6, 3, 4, 5, 6, 7, 8, 2, 3, 1]
    least_common = get_least_common_3(parts)
    assert set(least_common) == {6, 7, 8}


def test_can_compute_result():
    assert compute_result([1, 1, 1]) == 1 * 1 * 1
    assert compute_result([1, 2, 3]) == 1 * 2 * 3

