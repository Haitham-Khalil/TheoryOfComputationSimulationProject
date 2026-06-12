"""Turing Machine module view.

Reuses :class:`BaseView` (top bar, layout, example loading, validate flow) and
the shared :class:`SimulationPanel` (input, Run/Step/Reset, step log). The mode
selector lives in the left form (mirroring the PDA acceptance-mode radios), and
the canvas is repurposed as the **tape visualization**, updated per step through
the panel's ``on_step_change`` hook.
"""

import tkinter as tk
from tkinter import ttk

from core.simulation.tm_sim import simulate_tm
from core.turing.modes import TM_MODES, get_mode
from core.turing.tape import Tape
from core.validation import validate_tm_input
from examples.turing_examples import get_examples
from gui.base_view import BaseView
from gui.widgets.simulation_panel import SimulationPanel
from visualization.tape_renderer import draw_tape


class TMView(BaseView):
    def __init__(self, master, app):
        self._last_detail = None
        super().__init__(master, app, "Turing Machine — Addition",
                         get_examples())

    def bottom_title(self):
        return "Execution log"

    # -- form (left) ------------------------------------------------------- #
    def build_form(self, parent):
        ttk.Label(parent, text="Addition mode",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.mode_var = tk.StringVar(value=TM_MODES[0].key)
        for mode in TM_MODES:
            ttk.Radiobutton(parent, text=mode.label, value=mode.key,
                            variable=self.mode_var,
                            command=self._on_mode_change).pack(anchor="w")

        ttk.Separator(parent).pack(fill="x", pady=8)
        self.legend = ttk.Label(parent, text="", foreground="#555",
                                wraplength=240, justify="left")
        self.legend.pack(anchor="w")
        self._on_mode_change()

    # -- bottom panel ------------------------------------------------------ #
    def build_bottom(self, parent):
        self.sim = SimulationPanel(
            parent, self._simulate,
            input_hint="Format: A+B  (e.g. 101+11). Use Step to watch the head.",
            on_step_change=self._on_step)
        self.sim.pack(fill="both", expand=True, padx=6, pady=6)

    # -- mode helpers ------------------------------------------------------ #
    def current_mode(self):
        return get_mode(self.mode_var.get())

    def _on_mode_change(self):
        mode = self.current_mode()
        self.legend.configure(
            text=f"{mode.description}\n\nAllowed symbols: "
                 f"{', '.join(sorted(mode.symbols))}\nSeparator: "
                 f"{mode.separator}")

    # -- BaseView hooks ---------------------------------------------------- #
    def load_example(self, data):
        self.mode_var.set(data["mode"])
        self._on_mode_change()
        self.sim.input_var.set(data["input"])
        self.sim.reset()

    def collect_model(self):
        # The "model" here is the selected mode; the input lives in the panel.
        return self.current_mode()

    def validate_model(self, mode):
        validate_tm_input(self.sim.input_var.get(), mode)

    def show_model(self, mode):
        # "Build / Visualize" loads the input onto the tape at the start state.
        tm = mode.build()
        tape = Tape(self.sim.input_var.get(), tm.blank)
        self._render_tape({
            "step": 0, "state": tm.start_state, "head": tape.head,
            "cells": dict(tape.cells), "min": tape.min_index,
            "max": tape.max_index, "blank": tm.blank,
        })

    # -- simulation + tape rendering --------------------------------------- #
    def _simulate(self, text):
        mode = self.current_mode()
        validate_tm_input(text, mode)
        return simulate_tm(mode.build(), text)

    def _on_step(self, step):
        if step is None:
            self.canvas.delete("all")
            self._last_detail = None
        else:
            self._render_tape(step.detail)

    def _render_tape(self, detail):
        self._last_detail = detail
        draw_tape(self.canvas, detail)

    def redraw_canvas(self):
        if self._last_detail is not None:
            draw_tape(self.canvas, self._last_detail)
