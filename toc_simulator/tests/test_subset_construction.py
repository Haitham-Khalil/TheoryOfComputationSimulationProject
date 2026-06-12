"""Tests for epsilon-closure, NFA simulation and subset construction.

The key property: the converted DFA must accept exactly the same strings as the
original NFA.
"""

import unittest

from core.algorithms.subset_construction import nfa_to_dfa
from core.models import EPSILON, NFA
from core.simulation.dfa_sim import simulate_dfa
from core.simulation.nfa_sim import simulate_nfa


def a_star_b_star():
    """NFA for a*b* using an epsilon transition."""
    return NFA(
        states={"q0", "q1"},
        alphabet={"a", "b"},
        start_state="q0",
        accept_states={"q1"},
        transitions={
            ("q0", "a"): {"q0"},
            ("q0", EPSILON): {"q1"},
            ("q1", "b"): {"q1"},
        },
    )


def ends_with_ab():
    return NFA(
        states={"q0", "q1", "q2"},
        alphabet={"a", "b"},
        start_state="q0",
        accept_states={"q2"},
        transitions={
            ("q0", "a"): {"q0", "q1"},
            ("q0", "b"): {"q0"},
            ("q1", "b"): {"q2"},
        },
    )


class TestSubsetConstruction(unittest.TestCase):
    def test_nfa_accepts(self):
        nfa = a_star_b_star()
        self.assertTrue(simulate_nfa(nfa, "").accepted)
        self.assertTrue(simulate_nfa(nfa, "aabb").accepted)
        self.assertFalse(simulate_nfa(nfa, "ba").accepted)

    def test_dfa_matches_nfa(self):
        for nfa in (a_star_b_star(), ends_with_ab()):
            dfa, _ = nfa_to_dfa(nfa)
            for s in ["", "a", "b", "ab", "ba", "aabb", "abab", "aab", "bab"]:
                self.assertEqual(
                    simulate_nfa(nfa, s).accepted,
                    simulate_dfa(dfa, s).accepted,
                    msg=f"Mismatch on input '{s}'",
                )


if __name__ == "__main__":
    unittest.main()
