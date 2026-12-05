#!/usr/bin/env python3

from typing import Callable
from itertools import product

ButtonFunction = Callable[[int], int]
ButtonName = str
Button = tuple[ButtonName, ButtonFunction]
Buttons = list[Button]


def main():
    buttons = read_buttons()

    all_options = (
        find_options_with_x_presses(buttons, 0) |
        find_options_with_x_presses(buttons, 1) |
        find_options_with_x_presses(buttons, 2) |
        find_options_with_x_presses(buttons, 3)
    )

    print(sum(all_options))


def read_buttons() -> Buttons:
    return parse_buttons(input())


def parse_buttons(inputs: str) -> Buttons:
    buttons = []
    for name in inputs.replace("[", "").replace("]", "").split():
        if name[0] == "*":
            value = int(name[1])
            func = lambda x,  value=value: x * value
        elif name[0] == "/":
            value = int(name[1])
            func = lambda x,  value=value: x // value
        elif "->" in name:
            a = int(name[0])
            b = int(name[3])
            func = lambda x, a=a, b=b: int(str(x).replace(str(a), str(b)))
        elif name == "oct":
            func = lambda x: int(oct(x)[2:])
        elif name == "bksp":
            func = lambda x: 0 if x < 10 else int(str(x)[:-1])
        else:
            value = int(name)
            func = lambda x,  value=value: x * 10 + value

        buttons.append((name, func))

    return buttons


def find_options_with_x_presses(buttons: Buttons, x: int) -> set[int]:
    options: set[int] = set()
    for presses in product(buttons, repeat=x):    
        value = 0
        for name, button_function in presses:
            value = button_function(value)
        options.add(value)

    return options


if __name__ == "__main__":
    main()
