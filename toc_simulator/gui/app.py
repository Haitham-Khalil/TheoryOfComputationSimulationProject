"""Root application window: the main menu and navigation between modules.

A single root window swaps the active view in and out of one container frame.
Each module view is created fresh when opened (keeping navigation simple and
state isolated) and returns to the menu via its back button.

Adding a new module later -- e.g. a Turing machine -- means importing its view
and adding one entry to ``MODULES``; nothing else here changes.
"""

import tkinter as tk
from tkinter import ttk

from gui.dfa_view import DFAView
from gui.gnfa_view import GNFAView
from gui.nfa_view import NFAView
from gui.pda_view import PDAView
from gui.tm_view import TMView

# (label, view class). New automaton modules slot in here.
MODULES = [
    ("DFA", DFAView),
    ("NFA", NFAView),
    ("GNFA", GNFAView),
    ("PDA", PDAView),
    ("Turing Machine", TMView),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Theory of Computation Simulator")
        self.geometry("1080x720")
        self.minsize(900, 600)

        self._container = ttk.Frame(self)
        self._container.pack(fill="both", expand=True)
        self._current = None

        self.show_menu()

    def _clear(self):
        if self._current is not None:
            self._current.destroy()
            self._current = None

    def show_menu(self):
        self._clear()
        menu = ttk.Frame(self._container)
        menu.pack(fill="both", expand=True)
        self._current = menu

        ttk.Label(menu, text="Theory of Computation Simulator",
                  font=("Segoe UI", 22, "bold")).pack(pady=(60, 6))
        ttk.Label(menu, text="Select a module",
                  font=("Segoe UI", 12)).pack(pady=(0, 30))

        grid = ttk.Frame(menu)
        grid.pack()
        for index, (label, view_class) in enumerate(MODULES):
            btn = ttk.Button(grid, text=label, width=18,
                             command=lambda vc=view_class: self.show_module(vc))
            btn.grid(row=index // 2, column=index % 2, padx=12, pady=12,
                     ipady=14)

        ttk.Button(menu, text="Quit", command=self.destroy).pack(pady=30)

    def show_module(self, view_class):
        self._clear()
        view = view_class(self._container, self)
        view.pack(fill="both", expand=True)
        self._current = view
