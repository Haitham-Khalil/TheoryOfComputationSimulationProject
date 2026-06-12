"""Tests for the Turing-machine engine, builders, and input validation.

The addition machines are *generated*, so correctness is proven by comparing the
machine's output against Python's own arithmetic over many inputs.
"""

import unittest

from core.errors import ValidationError
from core.simulation.tm_sim import simulate_tm
from core.turing.builders import (build_positional_addition,
                                   build_unary_addition)
from core.turing.modes import get_mode
from core.validation import validate_tm_input


def _result(tm, text):
    outcome = simulate_tm(tm, text)
    assert outcome.accepted, f"{text!r} not accepted: {outcome.verdict}"
    return outcome.verdict.split("result: ")[1]


class TestUnaryAddition(unittest.TestCase):
    def test_unary(self):
        tm = build_unary_addition()
        for a in range(1, 8):
            for b in range(1, 8):
                text = f"{'1' * a}+{'1' * b}"
                self.assertEqual(_result(tm, text), "1" * (a + b), msg=text)


class TestBinaryAddition(unittest.TestCase):
    def test_binary_exhaustive(self):
        tm = build_positional_addition(2)
        for a in range(0, 32):
            for b in range(0, 32):
                text = f"{a:b}+{b:b}"
                self.assertEqual(_result(tm, text), f"{a + b:b}", msg=text)


class TestDecimalAddition(unittest.TestCase):
    def test_decimal_sweep(self):
        tm = build_positional_addition(10)
        for a in range(0, 150):
            for b in range(0, 150, 9):
                text = f"{a}+{b}"
                self.assertEqual(_result(tm, text), str(a + b), msg=text)

    def test_decimal_carry_edges(self):
        tm = build_positional_addition(10)
        for a, b in [(9, 1), (99, 1), (999, 1), (0, 0), (12345, 67890),
                     (1, 99999), (50, 50), (4, 123), (123, 4)]:
            self.assertEqual(_result(tm, f"{a}+{b}"), str(a + b))


class TestTMValidation(unittest.TestCase):
    def test_rejects_bad_symbols(self):
        binary = get_mode("binary")
        with self.assertRaises(ValidationError):
            validate_tm_input("12+1", binary)      # '2' not binary
        with self.assertRaises(ValidationError):
            validate_tm_input("101", binary)       # no separator
        with self.assertRaises(ValidationError):
            validate_tm_input("1+1+1", binary)     # two separators
        with self.assertRaises(ValidationError):
            validate_tm_input("+11", binary)       # empty operand

    def test_accepts_valid(self):
        validate_tm_input("101+11", get_mode("binary"))
        validate_tm_input("123+456", get_mode("decimal"))
        validate_tm_input("111+11", get_mode("unary"))


if __name__ == "__main__":
    unittest.main()
