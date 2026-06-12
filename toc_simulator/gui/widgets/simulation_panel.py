"""Reusable input-testing + step-by-step trace panel.

Driven by a single callback ``on_simulate(input_string) -> SimulationResult``.
The panel is automaton-agnostic: it just lists ``step.description`` lines and
shows the verdict, which is why DFA, NFA and PDA can all share it.

* **Run**  reveals the whole trace and the verdict at once.
* **Step** reveals one step at a time, then the verdict.
* **Reset** clears the trace.
"""

import tkinter as tk
from tkinter import ttk

from core.errors import SimulationError, ValidationError
from gui.widgets.messagebox import show_error


class SimulationPanel(ttk.Frame):
    def __init__(self, master, on_simulate, input_hint="",
                 on_step_change=None):
        super().__init__(master)
        self.on_simulate = on_simulate
        # Optional: notified with the currently-revealed Step (or None on reset)
        # so a view can sync an external visualization, e.g. a TM tape canvas.
        self.on_step_change = on_step_change
        self._result = None
        self._step_index = 0
        self._last_input = None

        controls = ttk.Frame(self)
        controls.pack(fill="x")
        ttk.Label(controls, text="Input:").pack(side="left")
        self.input_var = tk.StringVar()
        ttk.Entry(controls, textvariable=self.input_var, width=24).pack(
            side="left", padx=4)
        ttk.Button(controls, text="Run", command=self.run).pack(side="left")
        ttk.Button(controls, text="Step", command=self.step).pack(
            side="left", padx=2)
        ttk.Button(controls, text="Reset", command=self.reset).pack(
            side="left")

        if input_hint:
            ttk.Label(self, text=input_hint, foreground="#777",
                      font=("Segoe UI", 8)).pack(anchor="w")

        self.trace = tk.Text(self, height=10, width=48, state="disabled",
                             wrap="word", font=("Consolas", 9))
        self.trace.pack(fill="both", expand=True, pady=4)

        self.verdict = ttk.Label(self, text="", font=("Segoe UI", 10, "bold"))
        self.verdict.pack(anchor="w")

    # -- helpers ----------------------------------------------------------- #
    def _compute(self):
        """Run the callback, returning a result or None on a handled error."""
        text = self.input_var.get()
        try:
            self._result = self.on_simulate(text)
        except (ValidationError, SimulationError) as exc:
            show_error(str(exc))
            self._result = None
            return None
        self._last_input = text
        self._step_index = 0
        return self._result

    def _write(self, lines):
        self.trace.configure(state="normal")
        self.trace.delete("1.0", "end")
        self.trace.insert("end", "\n".join(lines))
        self.trace.configure(state="disabled")

    def _set_verdict(self, result):
        color = "#1a7f37" if result.accepted else "#b3261e"
        self.verdict.configure(text=result.verdict, foreground=color)

    def _emit(self, step):
        if self.on_step_change is not None:
            self.on_step_change(step)

    # -- button actions ---------------------------------------------------- #
    def run(self):
        if self._compute() is None:
            return
        lines = [f"{i + 1}. {s.description}"
                 for i, s in enumerate(self._result.steps)]
        self._write(lines)
        self._set_verdict(self._result)
        if self._result.steps:
            self._emit(self._result.steps[-1])

    def step(self):
        # Recompute if there is no result yet or the input changed.
        if self._result is None or self.input_var.get() != self._last_input:
            if self._compute() is None:
                return

        steps = self._result.steps
        if self._step_index < len(steps):
            current = steps[self._step_index]
            shown = steps[:self._step_index + 1]
            lines = [f"{i + 1}. {s.description}" for i, s in enumerate(shown)]
            if self._step_index < len(steps) - 1:
                lines.append("...")
            self._write(lines)
            self._emit(current)
            self._step_index += 1
            if self._step_index == len(steps):
                self._set_verdict(self._result)
        else:
            self._set_verdict(self._result)

    def reset(self):
        self._result = None
        self._step_index = 0
        self._last_input = None
        self._write([])
        self.verdict.configure(text="")
        self._emit(None)
