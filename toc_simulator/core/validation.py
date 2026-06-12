"""Comprehensive validation for every automaton type.

Each ``validate_*`` function stops at the **first** problem and raises
:class:`ValidationError` with a clear, user-facing message. The GUI catches that
exception and shows it in a popup, which is what guarantees the application never
crashes on bad input: no algorithm is ever handed a malformed model.
"""

from core.errors import ValidationError
from core.models import DFA, EPSILON, NFA, PDA


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def _validate_common(automaton) -> None:
    """Checks shared by DFA, NFA and PDA."""
    _require(bool(automaton.states), "The automaton has no states.")
    _require(bool(automaton.alphabet), "The alphabet is empty.")
    _require(
        EPSILON not in automaton.alphabet,
        "The alphabet may not contain the epsilon symbol.",
    )
    _require(
        bool(automaton.start_state),
        "No start state was specified.",
    )
    _require(
        automaton.start_state in automaton.states,
        f"Start state '{automaton.start_state}' is not in the set of states.",
    )
    for accept in automaton.accept_states:
        _require(
            accept in automaton.states,
            f"Accept state '{accept}' is not in the set of states.",
        )


def validate_dfa(dfa: DFA) -> None:
    _validate_common(dfa)
    seen = set()
    for (state, symbol), target in dfa.transitions.items():
        _require(
            state in dfa.states,
            f"Transition source state '{state}' is not in the set of states.",
        )
        _require(
            symbol in dfa.alphabet,
            f"Transition symbol '{symbol}' is not in the alphabet.",
        )
        _require(
            target in dfa.states,
            f"Transition target state '{target}' is not in the set of states.",
        )
        _require(
            (state, symbol) not in seen,
            f"DFA is nondeterministic: state '{state}' has more than one "
            f"transition on symbol '{symbol}'.",
        )
        seen.add((state, symbol))


def validate_nfa(nfa: NFA) -> None:
    _validate_common(nfa)
    for (state, symbol), targets in nfa.transitions.items():
        _require(
            state in nfa.states,
            f"Transition source state '{state}' is not in the set of states.",
        )
        _require(
            symbol == EPSILON or symbol in nfa.alphabet,
            f"Transition symbol '{symbol}' is not in the alphabet "
            f"(and is not epsilon).",
        )
        for target in targets:
            _require(
                target in nfa.states,
                f"Transition target state '{target}' is not in the set of "
                f"states.",
            )


def validate_pda(pda: PDA) -> None:
    _validate_common(pda)
    _require(bool(pda.stack_alphabet), "The stack alphabet is empty.")
    _require(
        pda.initial_stack_symbol in pda.stack_alphabet,
        f"Initial stack symbol '{pda.initial_stack_symbol}' is not in the "
        f"stack alphabet.",
    )
    for (state, inp, top), moves in pda.transitions.items():
        _require(
            state in pda.states,
            f"Transition source state '{state}' is not in the set of states.",
        )
        _require(
            inp == EPSILON or inp in pda.alphabet,
            f"Transition input symbol '{inp}' is not in the alphabet "
            f"(and is not epsilon).",
        )
        _require(
            top == EPSILON or top in pda.stack_alphabet,
            f"Transition stack-top symbol '{top}' is not in the stack alphabet "
            f"(and is not epsilon).",
        )
        for next_state, push in moves:
            _require(
                next_state in pda.states,
                f"Transition target state '{next_state}' is not in the set of "
                f"states.",
            )
            # An epsilon push means "push nothing" and is always valid.
            if push == EPSILON:
                continue
            for symbol in push:
                _require(
                    symbol in pda.stack_alphabet,
                    f"Push symbol '{symbol}' is not in the stack alphabet.",
                )


def validate_tm_input(text: str, mode) -> None:
    """Validate a Turing-machine addition input for the selected mode.

    ``mode`` is duck-typed (it just needs ``separator``, ``symbols`` and
    ``label``), so this lives here without importing the mode registry.
    """
    sep = mode.separator
    _require(text != "", "Input is empty.")
    _require(sep in text, f"Input must contain a '{sep}' separator.")
    parts = text.split(sep)
    _require(len(parts) == 2,
             f"Input must contain exactly one '{sep}' separator.")
    left, right = parts
    _require(left != "" and right != "",
             f"Both operands around '{sep}' must be non-empty.")
    allowed = ", ".join(sorted(mode.symbols))
    for symbol in left + right:
        _require(
            symbol in mode.symbols,
            f"Symbol '{symbol}' is not valid for {mode.label} addition "
            f"(allowed: {allowed}).",
        )
