import pytest
from part1 import parse_password_specs, extend_one_step, find_password, PasswordSpecs


@pytest.fixture
def specs() -> PasswordSpecs:
    return parse_password_specs(open("example.txt"))


def test_parse_password_specs(specs):
    assert specs == ("abcde", 60, 8)


def test_extend_one_step(specs):
    step, extended_seed = extend_one_step(0, specs[0])
    assert extended_seed == "abcdea"


def test_extend_two_steps(specs):
    step, extended_seed = extend_one_step(1, "abcdea")
    assert extended_seed == "abcdeacb"


def test_extend_three_steps(specs):
    step, extended_seed = extend_one_step(2, "abcdeacb")
    assert extended_seed == "abcdeacbedc"


def test_find_password(specs):
    password = find_password(specs)
    assert password == "dceacbed"
