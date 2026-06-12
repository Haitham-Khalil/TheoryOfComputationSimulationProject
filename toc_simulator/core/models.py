"""Data models for every automaton type.

These are *pure data* containers (dataclasses). They hold no GUI code and no
algorithm logic beyond trivial helpers, which keeps them reusable from tests,
scripts, and the GUI alike.

Conventions
-----------
* States and symbols are plain strings.
* The empty string (epsilon) is represented everywhere by ``EPSILON``.
* DFA / NFA / PDA share the :class:`Automaton` base so that validation and
  visualization can reuse the common state/alphabet/start/accept structure.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

# Single source of truth for the epsilon symbol used across the whole project.
EPSILON = "ε"

# Symbols recognised in the GUI as "epsilon" when typed by the user.
EPSILON_INPUTS = {"", "eps", "epsilon", "e", "ε", "λ", "lambda"}


@dataclass
class Automaton:
    """Fields common to DFA, NFA and PDA."""

    states: Set[str]
    alphabet: Set[str]
    start_state: str
    accept_states: Set[str]


@dataclass
class DFA(Automaton):
    """Deterministic finite automaton.

    ``transitions`` maps ``(state, symbol) -> next_state``. Determinism means at
    most one entry per ``(state, symbol)`` pair.
    """

    transitions: Dict[Tuple[str, str], str] = field(default_factory=dict)


@dataclass
class NFA(Automaton):
    """Nondeterministic finite automaton (with epsilon transitions).

    ``transitions`` maps ``(state, symbol) -> {states}``. ``symbol`` may be
    :data:`EPSILON`.
    """

    transitions: Dict[Tuple[str, str], Set[str]] = field(default_factory=dict)


@dataclass
class PDA(Automaton):
    """Pushdown automaton.

    ``transitions`` maps ``(state, input_symbol, stack_top) -> {(next_state,
    push_string)}`` where:

    * ``input_symbol`` may be :data:`EPSILON` (do not consume input).
    * ``stack_top`` may be :data:`EPSILON` (do not pop the stack).
    * ``push_string`` is pushed top-first: its **leftmost** character becomes the
      new top of the stack. :data:`EPSILON` pushes nothing.
    """

    stack_alphabet: Set[str] = field(default_factory=set)
    initial_stack_symbol: str = "Z"
    transitions: Dict[Tuple[str, str, str], Set[Tuple[str, str]]] = field(
        default_factory=dict
    )


@dataclass
class GNFA:
    """Generalized NFA used purely as an intermediate artifact for DFA -> regex.

    It is never typed by a user; it is produced by the state-elimination
    algorithm. Edges are labelled with regular expressions. A missing edge is
    treated as the empty-language regex by the algorithm.
    """

    states: List[str]
    start_state: str
    accept_state: str
    transitions: Dict[Tuple[str, str], str] = field(default_factory=dict)


@dataclass
class TuringMachine:
    """Single-tape deterministic Turing machine.

    ``transitions`` maps ``(state, read_symbol) -> (next_state, write_symbol,
    move)`` where ``move`` is one of ``'L'`` (left), ``'R'`` (right) or ``'S'``
    (stay). A missing ``(state, read)`` entry means the machine halts. Reaching a
    state in ``accept_states`` halts with acceptance.

    The model is deliberately generic: the unary/binary/decimal addition
    machines are all *generated* into this same structure (see
    ``core/turing/builders.py``), so one engine and one model serve every mode.
    """

    states: Set[str]
    input_alphabet: Set[str]
    tape_alphabet: Set[str]
    blank: str
    start_state: str
    accept_states: Set[str]
    transitions: Dict[Tuple[str, str], Tuple[str, str, str]] = field(
        default_factory=dict)
