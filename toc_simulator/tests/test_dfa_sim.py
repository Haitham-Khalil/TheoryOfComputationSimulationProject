"""Tests for DFA validation and simulation."""

import unittest

from core.errors import ValidationError
from core.models import DFA
from core.simulation.dfa_sim import simulate_dfa
from core.validation import validate_dfa


def ends_with_a():
    return DFA(
        states={"q0", "q1"},
        alphabet={"a", "b"},
        start_state="q0",
        accept_states={"q1"},
        transitions={
            ("q0", "a"): "q1", ("q0", "b"): "q0",
            ("q1", "a"): "q1", ("q1", "b"): "q0",
        },
    )


class TestDFA(unittest.TestCase):
    def test_accepts_and_rejects(self):
        dfa = ends_with_a()
        self.assertTrue(simulate_dfa(dfa, "ba").accepted)
        self.assertTrue(simulate_dfa(dfa, "aba").accepted)
        self.assertFalse(simulate_dfa(dfa, "ab").accepted)
        self.assertFalse(simulate_dfa(dfa, "").accepted)

    def test_symbol_not_in_alphabet(self):
        self.assertFalse(simulate_dfa(ends_with_a(), "ac").accepted)

    def test_validation_catches_bad_start(self):
        dfa = ends_with_a()
        dfa.start_state = "nope"
        with self.assertRaises(ValidationError):
            validate_dfa(dfa)

    def test_validation_catches_bad_transition_target(self):
        dfa = ends_with_a()
        dfa.transitions[("q1", "a")] = "ghost"
        with self.assertRaises(ValidationError):
            validate_dfa(dfa)

    def test_valid_machine_passes(self):
        validate_dfa(ends_with_a())  # should not raise


if __name__ == "__main__":
    unittest.main()
