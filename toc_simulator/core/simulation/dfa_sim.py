"""Step-by-step DFA simulation."""

from core.models import DFA
from core.simulation.base import SimulationResult, Step


def simulate_dfa(dfa: DFA, input_string: str) -> SimulationResult:
    steps = [Step(f"Start in state {dfa.start_state}.",
                  {"state": dfa.start_state})]
    current = dfa.start_state

    for index, symbol in enumerate(input_string):
        if symbol not in dfa.alphabet:
            return SimulationResult(
                False, steps,
                f"Symbol '{symbol}' (position {index + 1}) is not in the "
                f"alphabet — REJECTED.",
            )
        key = (current, symbol)
        if key not in dfa.transitions:
            steps.append(Step(
                f"No transition from {current} on '{symbol}'.",
                {"state": current, "symbol": symbol},
            ))
            return SimulationResult(
                False, steps,
                f"No transition defined from state {current} on '{symbol}' — "
                f"REJECTED.",
            )
        nxt = dfa.transitions[key]
        steps.append(Step(
            f"Read '{symbol}':  {current} --{symbol}--> {nxt}",
            {"state": current, "symbol": symbol, "next": nxt},
        ))
        current = nxt

    accepted = current in dfa.accept_states
    verdict = (
        f"Input consumed. Final state {current} is accepting — ACCEPTED."
        if accepted else
        f"Input consumed. Final state {current} is not accepting — REJECTED."
    )
    return SimulationResult(accepted, steps, verdict)
