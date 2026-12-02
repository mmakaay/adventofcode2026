from part2 import optimize_program, run_program


def test_empty_program_is_0_distance():
    assert run_program("") == 0


def test_optimize_program():
    assert optimize_program("roygbvroygbvroygbv") == list("rrrvvvbbbgggyyyooo")


def test_examples_from_assignment():
    assert run_program(optimize_program("rybryb")) == 32
    assert run_program(optimize_program("vrvbvg")) == 33
    assert run_program(optimize_program("groovyyoyo")) == 55
    assert run_program(optimize_program("roygbvroygbvroygbv")) == 103

