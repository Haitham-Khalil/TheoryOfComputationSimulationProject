"""Shared scaffold for every module screen.

``BaseView`` builds the common three-part layout -- a definition form on the
left, a visualization canvas on the right, and a bottom panel -- plus the top
bar (back button, title, example loader, validate button). Subclasses fill in
the automaton-specific pieces through a small set of hooks:

* :meth:`build_form`     -- populate the left definition panel
* :meth:`build_bottom`   -- populate the bottom panel (simulation, steps, ...)
* :meth:`collect_model`  -- read the form into a core model (may raise)
* :meth:`validate_model` -- call the appropriate core validator (may raise)
* :meth:`get_edges`      -- map a model to renderer ``(src, dst, label)`` edges
* :meth:`load_example`   -- populate the form from an example dict

This keeps each module view small and free of duplicated layout code, and means
adding a new automaton type (e.g. a Turing machine) is just another subclass.
"""

import tkinter as tk
from tkinter import ttk

from core.errors import ValidationError
from gui.widgets.messagebox import show_error, show_info
from visualization.renderer import draw_automaton


class BaseView(ttk.Frame):
    def __init__(self, master, app, title, examples):
        super().__init__(master)
        self.app = app
        self.title = title
        self.examples = examples
        self._cached_render = None  # (states, edges, start, accept)

        self._build_top_bar()

        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=8)

        # Left: definition form.
        left = ttk.LabelFrame(paned, text="Definition")
        paned.add(left, weight=1)
        self.form_panel = ttk.Frame(left)
        self.form_panel.pack(fill="both", expand=True, padx=8, pady=8)

        # Right: visualization (top) + bottom panel.
        right = ttk.PanedWindow(paned, orient="vertical")
        paned.add(right, weight=2)

        viz = ttk.LabelFrame(right, text="Visualization")
        right.add(viz, weight=3)
        self.canvas = tk.Canvas(viz, background="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.bottom_frame = ttk.LabelFrame(right, text=self.bottom_title())
        right.add(self.bottom_frame, weight=2)

        # Let subclasses populate the form and bottom panel.
        self.build_form(self.form_panel)
        self._build_form_buttons(self.form_panel)
        self.build_bottom(self.bottom_frame)

    # -- top bar ----------------------------------------------------------- #
    def _build_top_bar(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=(8, 0))
        ttk.Button(bar, text="← Menu",
                   command=self.app.show_menu).pack(side="left")
        ttk.Label(bar, text=self.title,
                  font=("Segoe UI", 13, "bold")).pack(side="left", padx=12)

        ttk.Button(bar, text="Validate",
                   command=self.on_validate).pack(side="right")
        self.example_var = tk.StringVar()
        names = [ex["name"] for ex in self.examples]
        combo = ttk.Combobox(bar, textvariable=self.example_var, values=names,
                             state="readonly", width=34)
        combo.pack(side="right", padx=4)
        if names:
            combo.current(0)
        ttk.Button(bar, text="Load example",
                   command=self.on_load_example).pack(side="right")

    def _build_form_buttons(self, parent):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="Build / Visualize",
                   command=self.on_visualize).pack(side="left")
        self.build_extra_buttons(row)

    # -- hooks for subclasses (override as needed) ------------------------- #
    def bottom_title(self):
        return "Simulation"

    def build_form(self, parent):
        raise NotImplementedError

    def build_bottom(self, parent):
        raise NotImplementedError

    def build_extra_buttons(self, parent):
        """Optional: add module-specific buttons next to Build / Visualize."""

    def collect_model(self):
        raise NotImplementedError

    def validate_model(self, model):
        raise NotImplementedError

    def get_edges(self, model):
        raise NotImplementedError

    def load_example(self, data):
        raise NotImplementedError

    # -- shared behaviour -------------------------------------------------- #
    def build_valid_model(self):
        """Collect + validate, returning a model or None (after showing an
        error popup). The single choke point that keeps bad models out of every
        algorithm."""
        try:
            model = self.collect_model()
            self.validate_model(model)
            return model
        except ValidationError as exc:
            show_error(str(exc))
            return None

    def on_validate(self):
        if self.build_valid_model() is not None:
            show_info("The definition is valid.", title="Validation")

    def on_load_example(self):
        name = self.example_var.get()
        for ex in self.examples:
            if ex["name"] == name:
                self.load_example(ex)
                return

    def on_visualize(self):
        model = self.build_valid_model()
        if model is not None:
            self.show_model(model)

    def show_model(self, model):
        edges = self.get_edges(model)
        self.render_automaton(model.states, edges, model.start_state,
                              model.accept_states)

    def render_automaton(self, states, edges, start_state, accept_states):
        self._cached_render = (list(states), list(edges), start_state,
                               set(accept_states))
        draw_automaton(self.canvas, states, edges, start_state, accept_states)

    def _on_canvas_configure(self, _event):
        self.redraw_canvas()

    def redraw_canvas(self):
        """Repaint the canvas on resize. Default redraws the cached automaton
        graph; modules with a different visualization (e.g. the Turing machine
        tape) override this."""
        if self._cached_render is not None:
            states, edges, start, accept = self._cached_render
            draw_automaton(self.canvas, states, edges, start, accept)
