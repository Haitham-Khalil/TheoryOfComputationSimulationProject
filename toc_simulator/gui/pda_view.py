"""PDA module view: define, visualize, validate and simulate a pushdown
automaton with both final-state and empty-stack acceptance."""

import tkinter as tk
from tkinter import ttk

from core.models import PDA
from core.parsing import normalize_symbol, split_list
from core.simulation.pda_sim import simulate_pda
from core.validation import validate_pda
from examples.pda_examples import get_examples
from gui.base_view import BaseView
from gui.widgets.form_fields import LabeledEntry, section_label
from gui.widgets.simulation_panel import SimulationPanel
from gui.widgets.transition_table import TransitionTable


class PDAView(BaseView):
    def __init__(self, master, app):
        super().__init__(master, app, "PDA Simulator", get_examples())

    def build_form(self, parent):
        self.states = LabeledEntry(parent, "States (comma-separated)")
        self.states.pack(fill="x", pady=2)
        self.alphabet = LabeledEntry(parent, "Input alphabet (comma-separated)")
        self.alphabet.pack(fill="x", pady=2)
        self.stack_alphabet = LabeledEntry(
            parent, "Stack alphabet (comma-separated)")
        self.stack_alphabet.pack(fill="x", pady=2)
        self.start = LabeledEntry(parent, "Start state")
        self.start.pack(fill="x", pady=2)
        self.initial_stack = LabeledEntry(parent, "Initial stack symbol",
                                          width=10)
        self.initial_stack.pack(fill="x", pady=2)
        self.accept = LabeledEntry(parent, "Accept states (comma-separated)")
        self.accept.pack(fill="x", pady=2)

        mode_row = ttk.Frame(parent)
        mode_row.pack(fill="x", pady=2)
        ttk.Label(mode_row, text="Acceptance:").pack(side="left")
        self.mode_var = tk.StringVar(value="final")
        ttk.Radiobutton(mode_row, text="Final state", value="final",
                        variable=self.mode_var).pack(side="left")
        ttk.Radiobutton(mode_row, text="Empty stack", value="empty",
                        variable=self.mode_var).pack(side="left")

        section_label(parent, "Transitions").pack(anchor="w", pady=(8, 0))
        self.table = TransitionTable(
            parent, ["From", "Input", "Pop", "To", "Push"], column_width=8)
        self.table.pack(fill="both", expand=True)
        ttk.Label(parent,
                  text="Blank/eps = ε. Push is top-first (leftmost = new top).",
                  foreground="#777", font=("Segoe UI", 8)).pack(anchor="w")

    def build_bottom(self, parent):
        self.sim = SimulationPanel(parent, self._simulate)
        self.sim.pack(fill="both", expand=True, padx=6, pady=6)

    def load_example(self, data):
        self.states.set(data["states"])
        self.alphabet.set(data["alphabet"])
        self.stack_alphabet.set(data["stack_alphabet"])
        self.start.set(data["start"])
        self.initial_stack.set(data["initial_stack"])
        self.accept.set(data["accept"])
        self.mode_var.set(data.get("mode", "final"))
        self.table.set_rows(data["transitions"])

    def collect_model(self):
        states = set(split_list(self.states.get()))
        alphabet = set(split_list(self.alphabet.get()))
        stack_alphabet = set(split_list(self.stack_alphabet.get()))
        start = self.start.get().strip()
        initial_stack = self.initial_stack.get().strip()
        accept = set(split_list(self.accept.get()))

        transitions = {}
        for row in self.table.get_rows():
            src, inp, pop, dst, push = (row + ("",) * 5)[:5]
            inp = normalize_symbol(inp, allow_epsilon=True)
            pop = normalize_symbol(pop, allow_epsilon=True)
            push = normalize_symbol(push, allow_epsilon=True)
            transitions.setdefault((src.strip(), inp, pop), set()).add(
                (dst.strip(), push))

        return PDA(states, alphabet, start, accept, stack_alphabet,
                   initial_stack, transitions)

    def validate_model(self, model):
        validate_pda(model)

    def get_edges(self, model):
        edges = []
        for (src, inp, pop), moves in model.transitions.items():
            for dst, push in moves:
                label = f"{inp},{pop}→{push}"
                edges.append((src, dst, label))
        return edges

    def _simulate(self, text):
        model = self.collect_model()
        validate_pda(model)
        self.show_model(model)
        return simulate_pda(model, text, self.mode_var.get())
