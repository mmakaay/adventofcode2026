#!/usr/bin/env python3

from typing import Callable
from itertools import product

ButtonFunction = Callable[[int], int]
Buttons = list[ButtonFunction]


def main():
    buttons = read_buttons()
    options = find_options_with_x_presses(buttons, 3)

    print(sum(options))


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
            func = lambda x: int('%o'%x)
        elif name == "bksp":
            func = lambda x: x//10
        else:
            value = int(name)
            func = lambda x,  value=value: x * 10 + value

        buttons.append(func)

    return buttons


def find_options_with_x_presses(buttons: Buttons, x: int) -> set[int]:
    options = {0}
    for _ in range(x):
        options |= {
            button_function(value)
            for value in options
            for button_function in buttons
        }
    return options


if __name__ == "__main__":
    main()
