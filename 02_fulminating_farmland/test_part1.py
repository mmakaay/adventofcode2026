from part1 import run_program


def test_empty_program_is_0_distance():
    assert run_program("") == 0


def test_going_to_same_waypoint_takes_6_steps():
    assert run_program("r")  == 0 + 6
    assert run_program("oo") == 1 + 6
    assert run_program("yy") == 2 + 6
    assert run_program("gg") == 3 + 6
    assert run_program("bb") == 4 + 6
    assert run_program("vv") == 5 + 6


def test_from_v_to_r_is_1_step():
    steps_to_v = run_program("v")
    assert run_program("vr") == steps_to_v + 1


def test_examples_from_assignment():
    assert run_program("obbvb") == 16
    assert run_program("roygbv") == 11
    assert run_program("vbgyor") == 30 
    assert run_program("vvvvvv") == 35 


