#!/usr/bin/env python3

from typing import Callable
from collections.abc import Iterator

ButtonFunction = Callable[[int], int]
ButtonName = str
Button = tuple[ButtonName, ButtonFunction]
Buttons = list[Button]


def main():
    buttons = read_buttons()
    all_options = find_all_options(buttons)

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


def find_all_options(buttons: Buttons) -> set[int]:
    options: set[int] = set()
    queue = [0]

    while queue:
        new_queue = []
        for value in queue:
            for _, button_function in buttons:
                new_value = button_function(value)
                if new_value <= 9999 and new_value not in options:
                    new_queue.append(new_value)
                    options.add(new_value)

        queue = new_queue

    return options


if __name__ == "__main__":
    main()
