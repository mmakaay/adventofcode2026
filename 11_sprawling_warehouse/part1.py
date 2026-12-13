#!/usr/bin/env python3

import sys
from collections.abc import Iterable
from typing import Callable

Instruction = Callable[[int], int] 
Program = list[Instruction]
Tokens = list[str]


def main():
    program = read_program(sys.stdin)
    result = execute(program, 421)

    print(result)


def read_program(lines: Iterable[str]) -> Program:

    def expect_assignment(tokens: Tokens) -> Instruction:
        assert tokens.pop(0) == "acc"
        assert tokens.pop(0) == "="

        if tokens[0] == "acc":
            return expect_acc_plus_number(tokens[1:])
        return expect_number_minus_acc(tokens)

    def expect_acc_plus_number(tokens: Tokens) -> Instruction:
        assert tokens.pop(0) == "+"
        value = int(tokens.pop(0))
        instruction = lambda acc: acc + value 
        return expect_optional_condition(tokens, instruction)

    def expect_number_minus_acc(tokens: Tokens) -> Instruction:
        value = int(tokens.pop(0))
        assert tokens.pop(0) == "-"
        assert tokens.pop(0) == "acc"
        instruction = lambda acc: value - acc
        return expect_optional_condition(tokens, instruction)

    def expect_optional_condition(tokens: Tokens, instruction: Instruction) -> Instruction:
        if not tokens:
            return instruction
        assert tokens.pop(0) == "if"
        assert tokens.pop(0) == "acc"
        assert (compare := tokens.pop(0)) in "<>"
        value = int(tokens.pop(0))
        assert not tokens
        if compare == "<":
            return lambda acc: instruction(acc) if acc < value else acc
        return lambda acc: instruction(acc) if acc > value else acc

    program: Program = []
    for  line in lines:
        tokens: Tokens = line.split()
        instruction = expect_assignment(tokens)
        program.append(instruction)

    return program


def execute(program: Program, value: int) -> int:
    acc = value
    print("START",acc)
    for instruction in program:
        acc = instruction(acc)
        print("  >>",acc)
    return acc



if __name__ == "__main__":
    main()
