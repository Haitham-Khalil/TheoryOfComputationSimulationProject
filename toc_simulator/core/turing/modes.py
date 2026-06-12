"""Registry of Turing-machine operation modes.

This is the single extension point for the module: to add a new operation
(another base, subtraction, a different encoding, ...) add one :class:`TMMode`
entry here. Nothing else -- engine, GUI, validation -- needs to change.
"""

from dataclasses import dataclass
from typing import Callable, Set

from core.models import TuringMachine
from core.turing.builders import (SEPARATOR, build_positional_addition,
                                   build_unary_addition)


@dataclass
class TMMode:
    key: str
    label: str
    symbols: Set[str]          # digit symbols accepted in the input
    separator: str
    build: Callable[[], TuringMachine]
    description: str


TM_MODES = [
    TMMode("unary", "Unary", {"1"}, SEPARATOR, build_unary_addition,
           "Add two unary numbers, e.g. 111+11 = 11111."),
    TMMode("binary", "Binary", set("01"), SEPARATOR,
           lambda: build_positional_addition(2),
           "Add two binary numbers, e.g. 101+11 = 1000."),
    TMMode("decimal", "Decimal", set("0123456789"), SEPARATOR,
           lambda: build_positional_addition(10),
           "Add two decimal numbers, e.g. 123+456 = 579."),
]


def get_mode(key: str) -> TMMode:
    for mode in TM_MODES:
        if mode.key == key:
            return mode
    raise KeyError(f"Unknown Turing-machine mode: {key}")
