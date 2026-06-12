"""Reusable finite-automaton form (states / alphabet / start / accept + table).

DFA, NFA and the GNFA module all collect the same kind of definition, so the
form widgets and the parsing of their raw text live here once instead of being
copied into three views.
"""

from core.errors import ValidationError
from core.parsing import normalize_symbol, split_list
from gui.widgets.form_fields import LabeledEntry
from gui.widgets.transition_table import TransitionTable


class FiniteAutomatonForm:
    """Owns the shared FA widgets and knows how to read/populate them."""

    def __init__(self, allow_epsilon):
        self.allow_epsilon = allow_epsilon
        self.states = None
        self.alphabet = None
        self.start = None
        self.accept = None
        self.table = None

    def build(self, parent):
        self.states = LabeledEntry(parent, "States (comma-separated)")
        self.states.pack(fill="x", pady=2)
        self.alphabet = LabeledEntry(parent, "Alphabet (comma-separated)")
        self.alphabet.pack(fill="x", pady=2)
        self.start = LabeledEntry(parent, "Start state")
        self.start.pack(fill="x", pady=2)
        self.accept = LabeledEntry(parent, "Accept states (comma-separated)")
        self.accept.pack(fill="x", pady=2)

        hint = "Leave Symbol blank or type 'eps' for ε" if self.allow_epsilon \
            else ""
        from gui.widgets.form_fields import section_label
        section_label(parent, "Transitions").pack(anchor="w", pady=(8, 0))
        self.table = TransitionTable(parent, ["From", "Symbol", "To"])
        self.table.pack(fill="both", expand=True)
        if hint:
            from tkinter import ttk
            ttk.Label(parent, text=hint, foreground="#777",
                      font=("Segoe UI", 8)).pack(anchor="w")

    def load(self, data):
        self.states.set(data["states"])
        self.alphabet.set(data["alphabet"])
        self.start.set(data["start"])
        self.accept.set(data["accept"])
        self.table.set_rows(data["transitions"])

    def read_common(self):
        """Return ``(states, alphabet, start, accept, rows)`` from the form."""
        states = set(split_list(self.states.get()))
        alphabet = set(split_list(self.alphabet.get()))
        start = self.start.get().strip()
        accept = set(split_list(self.accept.get()))
        rows = self.table.get_rows()
        return states, alphabet, start, accept, rows

    def normalize(self, symbol):
        return normalize_symbol(symbol, allow_epsilon=self.allow_epsilon)

    def read_dfa_transitions(self):
        """Parse the table into a deterministic ``(state, symbol) -> state`` map.

        Duplicate ``(state, symbol)`` rows are caught here, before the dict can
        silently overwrite them, so DFA nondeterminism is reported to the user.
        """
        transitions = {}
        for row in self.table.get_rows():
            src, symbol, dst = (row + ("", "", ""))[:3]
            src, symbol, dst = src.strip(), symbol.strip(), dst.strip()
            if (src, symbol) in transitions:
                raise ValidationError(
                    f"DFA is nondeterministic: state '{src}' has more than one "
                    f"transition on symbol '{symbol}'.")
            transitions[(src, symbol)] = dst
        return transitions

    def read_nfa_transitions(self):
        """Parse the table into a ``(state, symbol) -> {states}`` map."""
        transitions = {}
        for row in self.table.get_rows():
            src, symbol, dst = (row + ("", "", ""))[:3]
            symbol = self.normalize(symbol)
            transitions.setdefault((src.strip(), symbol), set()).add(
                dst.strip())
        return transitions
