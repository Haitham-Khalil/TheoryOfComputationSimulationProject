"""Step-by-step NFA simulation.

The active configuration is a *set* of states. On each input symbol we move from
every active state, then take the epsilon-closure of the result.
"""

from core.algorithms.epsilon_closure import epsilon_closure
from core.models import NFA
from core.simulation.base import SimulationResult, Step


def _fmt(states) -> str:
    return "{" + ", ".join(sorted(states)) + "}" if states else "{}"


def simulate_nfa(nfa: NFA, input_string: str) -> SimulationResult:
    current = epsilon_closure(nfa, {nfa.start_state})
    steps = [Step(
        f"Start: ε-closure({nfa.start_state}) = {_fmt(current)}",
        {"states": set(current)},
    )]

    for index, symbol in enumerate(input_string):
        if symbol not in nfa.alphabet:
            return SimulationResult(
                False, steps,
                f"Symbol '{symbol}' (position {index + 1}) is not in the "
                f"alphabet — REJECTED.",
            )
        moved = set()
        for state in current:
            moved |= nfa.transitions.get((state, symbol), set())
        current = epsilon_closure(nfa, moved)
        steps.append(Step(
            f"Read '{symbol}': move then ε-closure = {_fmt(current)}",
            {"symbol": symbol, "states": set(current)},
        ))
        if not current:
            return SimulationResult(
                False, steps,
                "No active states remain — REJECTED.",
            )

    accepted = bool(current & nfa.accept_states)
    matched = current & nfa.accept_states
    verdict = (
        f"Input consumed. Active set contains accepting state(s) "
        f"{_fmt(matched)} — ACCEPTED."
        if accepted else
        f"Input consumed. No active state is accepting — REJECTED."
    )
    return SimulationResult(accepted, steps, verdict)
