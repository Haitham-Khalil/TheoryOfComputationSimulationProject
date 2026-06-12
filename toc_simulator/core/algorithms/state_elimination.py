"""DFA -> GNFA -> regular expression via the state-elimination algorithm.

This module is written to *demonstrate the theory*: it builds an explicit GNFA
with fresh START/ACCEPT states, then rips out one interior state at a time,
recording every step so the GUI can show the construction unfolding.
"""

from typing import Dict, List, Tuple

from core.algorithms.regex_utils import EMPTY, EPS, concat, star, union
from core.models import DFA, GNFA

START = "START"
ACCEPT = "ACCEPT"


def dfa_to_gnfa(dfa: DFA) -> GNFA:
    """Wrap a DFA in a GNFA with unique start/accept states and regex labels."""
    states = [START] + sorted(dfa.states) + [ACCEPT]
    transitions: Dict[Tuple[str, str], str] = {}

    # Merge parallel DFA edges into a single union-labelled GNFA edge.
    for (src, symbol), dst in dfa.transitions.items():
        key = (src, dst)
        transitions[key] = union(transitions.get(key, EMPTY), symbol)

    # New start state -> old start state on epsilon.
    transitions[(START, dfa.start_state)] = EPS
    # Every old accept state -> new accept state on epsilon.
    for accept in dfa.accept_states:
        key = (accept, ACCEPT)
        transitions[key] = union(transitions.get(key, EMPTY), EPS)

    return GNFA(
        states=states,
        start_state=START,
        accept_state=ACCEPT,
        transitions=transitions,
    )


def _r(transitions, src, dst):
    """Current regex on edge src->dst (EMPTY if no such edge)."""
    return transitions.get((src, dst), EMPTY)


def eliminate(gnfa: GNFA) -> Tuple[str, List[str]]:
    """Run state elimination, returning ``(final_regex, step_log)``."""
    transitions = dict(gnfa.transitions)
    interior = [s for s in gnfa.states
                if s not in (gnfa.start_state, gnfa.accept_state)]
    log: List[str] = [
        f"Initial GNFA has interior states: "
        f"{', '.join(interior) if interior else '(none)'}."
    ]

    for rip in interior:
        self_loop = _r(transitions, rip, rip)
        loop_star = star(self_loop)

        # Sources can be any state with an edge into `rip` (never ACCEPT).
        sources = [s for s in gnfa.states
                   if s != rip and s != gnfa.accept_state]
        # Targets can be any state `rip` reaches (never START).
        targets = [t for t in gnfa.states
                   if t != rip and t != gnfa.start_state]

        for i in sources:
            for j in targets:
                bridge = concat(concat(_r(transitions, i, rip), loop_star),
                                _r(transitions, rip, j))
                if bridge == EMPTY:
                    continue
                new_label = union(_r(transitions, i, j), bridge)
                transitions[(i, j)] = new_label

        # Remove every edge touching the ripped state.
        for key in [k for k in transitions if rip in k]:
            del transitions[key]

        log.append(
            f"Eliminated state '{rip}'. "
            f"New regex {gnfa.start_state}->{gnfa.accept_state}: "
            f"{_r(transitions, gnfa.start_state, gnfa.accept_state)}"
        )

    final = _r(transitions, gnfa.start_state, gnfa.accept_state)
    log.append(f"Final regular expression: {final}")
    return final, log


def dfa_to_regex(dfa: DFA) -> Tuple[str, List[str]]:
    """Convenience: DFA straight to (regex, step_log)."""
    gnfa = dfa_to_gnfa(dfa)
    return eliminate(gnfa)
