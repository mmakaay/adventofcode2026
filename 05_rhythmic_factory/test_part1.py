from part1 import parse_buttons, find_options_with_x_presses

def test_parsing_no_buttons():
    assert parse_buttons("") == []


def test_parsing_number_button():
    [button] = parse_buttons("[2]")
    assert button[1](0) == 2 
    assert button[1](2) == 22 


def test_parsing_multiply_button():
    [button] = parse_buttons("[*3]")
    assert button[1](0) == 0 
    assert button[1](2) == 6 


def test_parsing_divide_button():
    [button] = parse_buttons("[/7]")
    assert button[1](118) == 16
    assert button[1](16) == 2


def test_parsing_replace_button():
    [button] = parse_buttons("[1->8]")
    assert button[1](101) == 808
    assert button[1](3) == 3
    [button] = parse_buttons("[0->8]")
    assert button[1](0) == 8


def test_parsing_oct_button():
    [button] = parse_buttons("oct")
    assert button[1](123) == 173
    assert button[1](173) == 255


def test_parsing_backspace_button():
    [button] = parse_buttons("bksp")
    assert button[1](26) == 2
    assert button[1](2) == 0


def test_parsing_example_buttons():
    [add9, times9, divide2, sub1with9, make8, backspace] = parse_buttons(
        "[9] [*9] [/2] [1->9] [oct] [bksp]"
    )

    assert add9[1](5) == 59
    assert times9[1](25) == 225
    assert divide2[1](225) == 112
    assert sub1with9[1](112) == 992
    assert make8[1](992) == 1740
    assert backspace[1](1740) == 174


def test_parsing_my_buttons():
    buttons = parse_buttons("[0->7] [*7] [1->9] [*6] [1] [6] [/3] [bksp] [oct]")

    value = 0
    for _, button_function in buttons:
        value = button_function(value)

    assert value == 1724


def test_count_find_options():
    buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")

    assert (o1 := find_options_with_x_presses(buttons, 0)) == {0}
    assert (o2 := find_options_with_x_presses(buttons, 1)) == {0, 9}
    assert (o3 := find_options_with_x_presses(buttons, 2)) == {
        0, 4, 9, 11, 81, 99,
    }
    assert (o4 := find_options_with_x_presses(buttons, 3)) == {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 143, 36, 40, 49,
        819, 81, 89, 729, 99, 999, 119, 121, 891,
    }

    all_options = o1 | o2 | o3 | o4
    assert  sum(all_options) == 4268


