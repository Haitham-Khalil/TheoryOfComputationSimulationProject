"""Step-by-step PDA simulation.

A PDA is nondeterministic, so we search the space of *instantaneous
descriptions* (IDs). An ID is ``(state, input_position, stack)`` where ``stack``
is a string whose index 0 is the top of the stack.

We use a breadth-first search with a visited-set (so epsilon cycles terminate)
and a hard bound on the number of explored IDs. When an accepting ID is found we
walk parent pointers back to the start to produce the step-by-step trace of one
accepting computation.

Acceptance modes
----------------
* ``"final"``: input fully consumed **and** state is accepting.
* ``"empty"``: input fully consumed **and** stack is empty.
"""

from collections import deque

from core.models import EPSILON, PDA
from core.simulation.base import SimulationResult, Step

# Safety bound: stops pathological epsilon-push automata from running forever.
MAX_CONFIGURATIONS = 20000


def _stack_str(stack: str) -> str:
    return stack if stack else "ε (empty)"


def _is_accepting(pda: PDA, state: str, pos: int, stack: str, mode: str,
                  input_len: int) -> bool:
    if pos != input_len:
        return False
    if mode == "final":
        return state in pda.accept_states
    return stack == ""  # empty-stack acceptance


def _applicable_moves(pda: PDA, state: str, pos: int, stack: str,
                      input_string: str):
    """Yield ``(label, next_state, new_stack, consumed)`` for every transition
    applicable to the current ID."""
    top = stack[0] if stack else ""
    next_input = input_string[pos] if pos < len(input_string) else None

    # Each transition can read an input symbol or epsilon, and pop the top
    # symbol or epsilon (no pop).
    for input_sym in filter(None, {next_input, EPSILON}):
        for stack_sym in {top, EPSILON} if top else {EPSILON}:
            moves = pda.transitions.get((state, input_sym, stack_sym))
            if not moves:
                continue
            popped = stack[1:] if stack_sym != EPSILON else stack
            consumed = input_sym != EPSILON
            for next_state, push in moves:
                pushed = "" if push == EPSILON else push
                new_stack = pushed + popped
                read = input_sym if input_sym != EPSILON else "ε"
                pop_desc = stack_sym if stack_sym != EPSILON else "ε"
                push_desc = push if push != EPSILON else "ε"
                label = (f"({state}, read {read}, pop {pop_desc}) -> "
                         f"({next_state}, push {push_desc})")
                yield label, next_state, new_stack, consumed


def simulate_pda(pda: PDA, input_string: str, mode: str = "final") \
        -> SimulationResult:
    if mode not in ("final", "empty"):
        mode = "final"

    start_id = (pda.start_state, 0, pda.initial_stack_symbol)
    # parent maps child ID -> (parent ID, transition label that produced child)
    parent = {start_id: (None, None)}
    queue = deque([start_id])
    explored = 0

    accepting_id = None
    while queue and explored < MAX_CONFIGURATIONS:
        state, pos, stack = queue.popleft()
        explored += 1

        if _is_accepting(pda, state, pos, stack, mode, len(input_string)):
            accepting_id = (state, pos, stack)
            break

        for label, nxt, new_stack, consumed in _applicable_moves(
                pda, state, pos, stack, input_string):
            child = (nxt, pos + (1 if consumed else 0), new_stack)
            if child not in parent:
                parent[child] = ((state, pos, stack), label)
                queue.append(child)

    if accepting_id is None:
        reason = ("explored the configuration limit without accepting"
                  if explored >= MAX_CONFIGURATIONS
                  else "no accepting computation exists")
        mode_text = ("final state" if mode == "final" else "empty stack")
        return SimulationResult(
            False, _trace_to_dead_end(pda, input_string),
            f"REJECTED (by {mode_text}): {reason}.",
        )

    steps = _reconstruct(parent, accepting_id, pda, input_string)
    mode_text = ("final state" if mode == "final" else "empty stack")
    return SimulationResult(
        True, steps, f"ACCEPTED by {mode_text}.",
    )


def _reconstruct(parent, accepting_id, pda, input_string):
    """Walk parent pointers from the accepting ID back to the start."""
    path = []
    node = accepting_id
    while node is not None:
        prev, label = parent[node]
        path.append((node, label))
        node = prev
    path.reverse()

    steps = []
    for idx, (config, label) in enumerate(path):
        state, pos, stack = config
        remaining = input_string[pos:] or "ε"
        if idx == 0:
            desc = (f"Start: state {state}, remaining '{remaining}', "
                    f"stack [{_stack_str(stack)}]")
        else:
            desc = (f"Apply {label}\n        -> state {state}, "
                    f"remaining '{remaining}', stack [{_stack_str(stack)}]")
        steps.append(Step(desc, {"state": state, "pos": pos, "stack": stack}))
    return steps


def _trace_to_dead_end(pda, input_string):
    """A minimal trace for rejected inputs: just show the start configuration."""
    stack = pda.initial_stack_symbol
    return [Step(
        f"Start: state {pda.start_state}, remaining "
        f"'{input_string or 'ε'}', stack [{_stack_str(stack)}]",
        {"state": pda.start_state, "pos": 0, "stack": stack},
    )]
