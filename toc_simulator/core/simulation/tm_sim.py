"""Deterministic single-tape Turing-machine execution.

Reuses the shared :class:`Step` / :class:`SimulationResult` types, so the GUI's
existing simulation panel drives the TM trace exactly as it does for DFA/NFA/PDA.

Each step describes the configuration *before* a transition is applied -- the
current state, the tape (with a caret under the head), and the transition about
to fire -- matching the requested display format::

    State q5 · applied (q5,1) -> (q6,X,R)
        Tape: 111X11_
              ^
"""

from typing import Optional, Tuple

from core.models import TuringMachine
from core.simulation.base import SimulationResult, Step
from core.turing.tape import Tape

# Generous bound so genuinely looping machines stop instead of hanging the GUI.
MAX_STEPS = 20000


def _ascii_tape(tape: Tape) -> Tuple[str, str]:
    """Return ``(tape_line, caret_line)`` with the caret under the head."""
    lo, hi = tape.window()
    cells = tape.cells_in(lo, hi)
    tape_line = "".join(sym for _, sym in cells)
    caret_col = tape.head - lo
    caret_line = " " * caret_col + "^"
    return tape_line, caret_line


def _snapshot(step_no: int, state: str, tape: Tape,
              transition: Optional[Tuple]) -> Step:
    tape_line, caret_line = _ascii_tape(tape)
    if transition is not None:
        read, nstate, write, move = transition
        header = (f"State {state} · applied "
                  f"({state},{read}) -> ({nstate},{write},{move})")
    else:
        header = f"State {state} · halt"
    description = (f"{header}\n"
                  f"    Tape: {tape_line}\n"
                  f"          {caret_line}")
    detail = {
        "step": step_no,
        "state": state,
        "head": tape.head,
        "cells": dict(tape.cells),
        "min": tape.min_index,
        "max": tape.max_index,
        "blank": tape.blank,
    }
    return Step(description, detail)


def simulate_tm(tm: TuringMachine, input_string: str,
                max_steps: int = MAX_STEPS) -> SimulationResult:
    tape = Tape(input_string, tm.blank)
    state = tm.start_state
    steps = []

    for step_no in range(max_steps):
        if state in tm.accept_states:
            steps.append(_snapshot(step_no, state, tape, None))
            result = tape.contents()
            return SimulationResult(
                True, steps, f"ACCEPTED — result: {result}")

        read = tape.read()
        transition = tm.transitions.get((state, read))
        if transition is None:
            steps.append(_snapshot(step_no, state, tape, None))
            return SimulationResult(
                False, steps,
                f"Halted in non-accepting state '{state}' "
                f"(no transition on '{read}').")

        nstate, write, move = transition
        steps.append(_snapshot(step_no, state, tape,
                               (read, nstate, write, move)))
        tape.write(write)
        tape.move(move)
        state = nstate

    return SimulationResult(
        False, steps, f"Did not halt within {max_steps} steps.")
