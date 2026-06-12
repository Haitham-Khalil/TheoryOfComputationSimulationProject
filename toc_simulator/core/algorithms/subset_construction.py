"""NFA -> DFA conversion via the subset (powerset) construction.

Each DFA state corresponds to a *set* of NFA states. We start from the
epsilon-closure of the NFA start state and explore reachable subsets. A subset
that has no outgoing move on some symbol leads to a trap (dead) state, which is
added only if it is actually reached, keeping the result readable.

Returns the resulting :class:`DFA` plus a mapping from each generated DFA state
name to the NFA subset it represents (handy for inspection in the GUI).
"""

from typing import Dict, FrozenSet, Tuple

from core.algorithms.epsilon_closure import epsilon_closure
from core.models import DFA, NFA

TRAP_STATE = "∅"


def _name(subset: FrozenSet[str]) -> str:
    if not subset:
        return TRAP_STATE
    return "{" + ",".join(sorted(subset)) + "}"


def nfa_to_dfa(nfa: NFA) -> Tuple[DFA, Dict[str, FrozenSet[str]]]:
    start_subset = frozenset(epsilon_closure(nfa, {nfa.start_state}))

    transitions: Dict[Tuple[str, str], str] = {}
    subsets = {start_subset}
    unmarked = [start_subset]
    trap_needed = False

    while unmarked:
        subset = unmarked.pop()
        for symbol in sorted(nfa.alphabet):
            moved = set()
            for state in subset:
                moved |= nfa.transitions.get((state, symbol), set())
            target = frozenset(epsilon_closure(nfa, moved))

            if not target:
                trap_needed = True
            transitions[(_name(subset), symbol)] = _name(target)

            if target and target not in subsets:
                subsets.add(target)
                unmarked.append(target)

    states = {_name(s) for s in subsets}
    if trap_needed:
        states.add(TRAP_STATE)
        # The trap state loops to itself on every symbol.
        for symbol in nfa.alphabet:
            transitions[(TRAP_STATE, symbol)] = TRAP_STATE

    accept_states = {
        _name(s) for s in subsets if s & nfa.accept_states
    }

    dfa = DFA(
        states=states,
        alphabet=set(nfa.alphabet),
        start_state=_name(start_subset),
        accept_states=accept_states,
        transitions=transitions,
    )
    mapping = {_name(s): s for s in subsets}
    if trap_needed:
        mapping[TRAP_STATE] = frozenset()
    return dfa, mapping
