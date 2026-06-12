"""DFA module view: define, visualize, validate and simulate a DFA."""

from core.models import DFA
from core.simulation.dfa_sim import simulate_dfa
from core.validation import validate_dfa
from examples.dfa_examples import get_examples
from gui.base_view import BaseView
from gui.fa_form import FiniteAutomatonForm
from gui.widgets.simulation_panel import SimulationPanel


class DFAView(BaseView):
    def __init__(self, master, app):
        self.form = FiniteAutomatonForm(allow_epsilon=False)
        super().__init__(master, app, "DFA Simulator", get_examples())

    def build_form(self, parent):
        self.form.build(parent)

    def build_bottom(self, parent):
        self.sim = SimulationPanel(parent, self._simulate,
                                   input_hint="Empty input tests the start "
                                              "state directly.")
        self.sim.pack(fill="both", expand=True, padx=6, pady=6)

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

    def _simulate(self, text):
        model = self.collect_model()
        validate_dfa(model)
        self.show_model(model)
        return simulate_dfa(model, text)
