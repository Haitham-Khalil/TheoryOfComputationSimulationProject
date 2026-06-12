"""NFA module view: define (with epsilon), visualize, validate, simulate, and
convert to a DFA via subset construction."""

import tkinter as tk
from tkinter import ttk

from core.algorithms.subset_construction import nfa_to_dfa
from core.models import EPSILON, NFA
from core.simulation.nfa_sim import simulate_nfa
from core.validation import validate_nfa
from examples.nfa_examples import get_examples
from gui.base_view import BaseView
from gui.fa_form import FiniteAutomatonForm
from gui.widgets.simulation_panel import SimulationPanel
from visualization.renderer import draw_automaton


class NFAView(BaseView):
    def __init__(self, master, app):
        self.form = FiniteAutomatonForm(allow_epsilon=True)
        super().__init__(master, app, "NFA Simulator", get_examples())

    def build_form(self, parent):
        self.form.build(parent)

    def build_bottom(self, parent):
        self.sim = SimulationPanel(parent, self._simulate)
        self.sim.pack(fill="both", expand=True, padx=6, pady=6)

    def build_extra_buttons(self, parent):
        ttk.Button(parent, text="Convert NFA → DFA",
                   command=self._convert).pack(side="left", padx=6)

    def load_example(self, data):
        self.form.load(data)

    def collect_model(self):
        states, alphabet, start, accept, _ = self.form.read_common()
        transitions = self.form.read_nfa_transitions()
        return NFA(states, alphabet, start, accept, transitions)

    def validate_model(self, model):
        validate_nfa(model)

    def get_edges(self, model):
        edges = []
        for (src, symbol), targets in model.transitions.items():
            for dst in targets:
                edges.append((src, dst, symbol))
        return edges

    def _simulate(self, text):
        model = self.collect_model()
        validate_nfa(model)
        self.show_model(model)
        return simulate_nfa(model, text)

    # -- NFA -> DFA conversion -------------------------------------------- #
    def _convert(self):
        model = self.build_valid_model()
        if model is None:
            return
        dfa, mapping = nfa_to_dfa(model)
        self._open_dfa_window(dfa, mapping)

    def _open_dfa_window(self, dfa, mapping):
        win = tk.Toplevel(self)
        win.title("NFA → DFA  (subset construction)")
        win.geometry("760x560")

        paned = ttk.PanedWindow(win, orient="vertical")
        paned.pack(fill="both", expand=True, padx=6, pady=6)

        viz = ttk.LabelFrame(paned, text="Resulting DFA")
        paned.add(viz, weight=3)
        canvas = tk.Canvas(viz, background="white", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        edges = [(src, dst, symbol)
                 for (src, symbol), dst in dfa.transitions.items()]

        def redraw(_event=None):
            draw_automaton(canvas, dfa.states, edges, dfa.start_state,
                           dfa.accept_states)
        canvas.bind("<Configure>", redraw)

        info = ttk.LabelFrame(paned, text="DFA states (subset of NFA states)")
        paned.add(info, weight=2)
        text = tk.Text(info, height=10, wrap="word", font=("Consolas", 9))
        text.pack(fill="both", expand=True)

        lines = [f"Start state: {dfa.start_state}",
                 f"Accept states: {', '.join(sorted(dfa.accept_states)) or '∅'}",
                 ""]
        for name in sorted(mapping):
            subset = mapping[name]
            shown = "{" + ", ".join(sorted(subset)) + "}" if subset else "∅"
            lines.append(f"{name}  =  {shown}")
        text.insert("end", "\n".join(lines))
        text.configure(state="disabled")
