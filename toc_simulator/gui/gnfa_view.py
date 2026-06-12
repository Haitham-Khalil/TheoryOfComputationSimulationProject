"""GNFA module view: convert a DFA to a regular expression by state
elimination, showing every elimination step."""

import tkinter as tk
from tkinter import ttk

from core.models import DFA
from core.algorithms.state_elimination import dfa_to_regex
from core.validation import validate_dfa
from examples.gnfa_examples import get_examples
from gui.base_view import BaseView
from gui.fa_form import FiniteAutomatonForm


class GNFAView(BaseView):
    def __init__(self, master, app):
        self.form = FiniteAutomatonForm(allow_epsilon=False)
        super().__init__(master, app, "GNFA — DFA to Regular Expression",
                         get_examples())

    def bottom_title(self):
        return "State elimination"

    def build_form(self, parent):
        self.form.build(parent)

    def build_extra_buttons(self, parent):
        ttk.Button(parent, text="Generate Regular Expression",
                   command=self._generate).pack(side="left", padx=6)

    def build_bottom(self, parent):
        ttk.Label(parent, text="Resulting regular expression:",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=6,
                                                     pady=(6, 0))
        self.regex_var = tk.StringVar(value="—")
        ttk.Label(parent, textvariable=self.regex_var, foreground="#0a2540",
                  font=("Consolas", 12, "bold"), wraplength=420).pack(
            anchor="w", padx=6)

        ttk.Label(parent, text="Elimination steps:",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=6,
                                                     pady=(6, 0))
        self.steps = tk.Text(parent, height=9, wrap="word",
                             font=("Consolas", 9))
        self.steps.pack(fill="both", expand=True, padx=6, pady=(0, 6))

    def load_example(self, data):
        self.form.load(data)

    def collect_model(self):
        states, alphabet, start, accept, _ = self.form.read_common()
        transitions = self.form.read_dfa_transitions()
        return DFA(states, alphabet, start, accept, transitions)

    def validate_model(self, model):
        validate_dfa(model)

    def get_edges(self, model):
        return [(src, dst, symbol)
                for (src, symbol), dst in model.transitions.items()]

    def _generate(self):
        model = self.build_valid_model()
        if model is None:
            return
        self.show_model(model)
        regex, log = dfa_to_regex(model)
        self.regex_var.set(regex)
        self.steps.configure(state="normal")
        self.steps.delete("1.0", "end")
        self.steps.insert("end", "\n".join(
            f"{i + 1}. {line}" for i, line in enumerate(log)))
        self.steps.configure(state="disabled")
