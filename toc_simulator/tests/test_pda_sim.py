"""Tests for PDA simulation in both acceptance modes."""

import unittest

from core.models import EPSILON, PDA
from core.simulation.pda_sim import simulate_pda


def anbn_final_state():
    return PDA(
        states={"q0", "q1", "qacc"},
        alphabet={"a", "b"},
        start_state="q0",
        accept_states={"qacc"},
        stack_alphabet={"Z", "A"},
        initial_stack_symbol="Z",
        transitions={
            ("q0", "a", "Z"): {("q0", "AZ")},
            ("q0", "a", "A"): {("q0", "AA")},
            ("q0", EPSILON, "Z"): {("qacc", "Z")},
            ("q0", "b", "A"): {("q1", EPSILON)},
            ("q1", "b", "A"): {("q1", EPSILON)},
            ("q1", EPSILON, "Z"): {("qacc", "Z")},
        },
    )


class TestPDA(unittest.TestCase):
    def test_final_state_acceptance(self):
        pda = anbn_final_state()
        for s in ["", "ab", "aabb", "aaabbb"]:
            self.assertTrue(simulate_pda(pda, s, "final").accepted,
                            msg=f"should accept '{s}'")
        for s in ["a", "b", "abb", "aab", "ba"]:
            self.assertFalse(simulate_pda(pda, s, "final").accepted,
                             msg=f"should reject '{s}'")


if __name__ == "__main__":
    unittest.main()
