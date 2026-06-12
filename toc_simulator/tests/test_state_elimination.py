"""Tests for the regex combinators and DFA -> regex state elimination."""

import unittest

from core.algorithms.regex_utils import EMPTY, EPS, concat, star, union
from core.algorithms.state_elimination import dfa_to_regex
from core.models import DFA


class TestRegexUtils(unittest.TestCase):
    def test_identities(self):
        self.assertEqual(union(EMPTY, "a"), "a")
        self.assertEqual(union("a", EMPTY), "a")
        self.assertEqual(concat(EPS, "a"), "a")
        self.assertEqual(concat("a", EPS), "a")
        self.assertEqual(concat(EMPTY, "a"), EMPTY)
        self.assertEqual(star(EMPTY), EPS)
        self.assertEqual(star(EPS), EPS)

    def test_parenthesisation(self):
        self.assertEqual(star("a"), "a*")
        self.assertEqual(star("ab"), "(ab)*")
        self.assertEqual(concat(union("a", "b"), "c"), "(a|b)c")


class TestStateElimination(unittest.TestCase):
    def test_produces_a_regex(self):
        # DFA over {a,b} accepting strings ending in 'a'.
        dfa = DFA(
            states={"q0", "q1"},
            alphabet={"a", "b"},
            start_state="q0",
            accept_states={"q1"},
            transitions={
                ("q0", "a"): "q1", ("q0", "b"): "q0",
                ("q1", "a"): "q1", ("q1", "b"): "q0",
            },
        )
        regex, log = dfa_to_regex(dfa)
        self.assertIsInstance(regex, str)
        self.assertTrue(regex)
        self.assertNotEqual(regex, EMPTY)
        # The log records each elimination plus the final line.
        self.assertTrue(any("Final regular expression" in line
                            for line in log))


if __name__ == "__main__":
    unittest.main()
