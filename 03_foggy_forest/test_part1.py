from part1 import parse_map, count_squares


def test_can_parse_map():
    trees = parse_map([
        "#.#.#",
        ".....",
        "#.#.#",
        ".....",
        "#.#.#",
    ])

    print(trees)
    assert trees == {
        (4, 4), (2, 4), (4, 0), (0, 4),
        (0, 0), (2, 0), (4, 2), (0, 2), (2, 2),
    }


def test_simplest_forest_without_squares():
    assert count_squares(set()) == 0


def test_simplest_forest_with_on_square():
    assert count_squares({(0, 0), (1, 0), (0, 1), (1, 1)})


def test_simplest_forest_with_two_squares():
    assert count_squares(parse_map([
        "###",
        "###",
    ])) == 2

    assert count_squares(parse_map([
        "##",
        "##",
        "##",
    ])) == 2


def test_examples_from_assignment():
    assert count_squares(parse_map([
        "#.###",
        ".##.#",
        "##.##",
        ".#.#.",
        ".##.#",
    ])) == 1

    assert count_squares(parse_map([
        "#..#",
        ".##.",
        ".##.",
        "#..#",
    ])) == 2

    assert count_squares(parse_map([
        "#.#.#",
        ".....",
        "#.#.#",
        ".....",
        "#.#.#",
    ])) == 5

def test_most_complex_example_from_assignment():
    assert count_squares(parse_map([
        "#####",
        "#####",
        "#####",
        "#####",
        "#####",
    ])) == 30


