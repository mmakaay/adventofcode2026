from part2 import parse_buttons, find_all_options


def test_no_buttons():
    buttons = parse_buttons("")
    all_options = find_all_options(buttons)
    assert sum(all_options) == 0


def test_one_button():
    buttons = parse_buttons("[1]")
    all_options = find_all_options(buttons)
    assert all_options == {1, 11, 111, 1111}


def test_two_buttons():
    buttons = parse_buttons("[7] [*9]")
    all_options = find_all_options(buttons)
    assert all_options == {
        0, 7777, 5733, 7, 777, 6377, 77, 5677,
        5103, 6993, 6237, 693, 567, 6937, 637, 63,
    }


def test_example():
    buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
    all_options = find_all_options(buttons)
    assert sum(all_options) == 35332647


def test_mine():
    buttons = parse_buttons("[0->7] [*7] [1->9] [*6] [1] [6] [/3] [bksp] [oct]")
    all_options = find_all_options(buttons)
    assert sum(all_options) == 41386628

