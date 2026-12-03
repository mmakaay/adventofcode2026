from part2 import parse_map, count_squares


def test_examples_from_assignment():
    assert count_squares(parse_map([
        "#..#..#",
        ".......",
        ".......",
        "#..#..#",
        ".......",
        ".......",
        "#..#..#",
    ])) == 6

    assert count_squares(parse_map([
        "..#....",
        "....#..",
        ".#....#",
        "...#...",
        "#....#.",
        "..#....",
        "....#..",
    ])) == 6

    assert count_squares(parse_map([
        "#.###",
        ".##.#",
        "##.##",
        ".#.#.",
        ".##.#",
    ])) == 5

    assert count_squares(parse_map([
        "#.#.#",
        ".....",
        "#.#.#",
        ".....",
        "#.#.#",
    ])) == 6


def test_most_complex_example_from_assignment():
    assert count_squares(parse_map([
        "#######",
        "#######",
        "#######",
        "#######",
        "#######",
        "#######",
        "#######",
    ])) == 196 


