"""Epsilon-closure: the set of states reachable using only epsilon moves.

Shared by NFA simulation and by subset construction, so it lives in its own
module to avoid duplicating the graph search.
"""

from typing import Iterable, Set

from core.models import EPSILON, NFA


def epsilon_closure(nfa: NFA, states: Iterable[str]) -> Set[str]:
    closure = set(states)
    stack = list(closure)
    while stack:
        state = stack.pop()
        for target in nfa.transitions.get((state, EPSILON), set()):
            if target not in closure:
                closure.add(target)
                stack.append(target)
    return closure
