"""A dynamic, scrollable transition table.

Columns are configurable, so the same widget serves DFA/NFA (from, symbol, to)
and PDA (from, input, pop, to, push). Each row is a set of Entry boxes plus a
remove button; an "add row" button appends blank rows.

``get_rows()`` returns a list of string tuples; ``set_rows()`` replaces the
contents. The widget knows nothing about automata semantics -- parsing and
validation happen in the core layer.
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Sequence, Tuple


class TransitionTable(ttk.Frame):
    def __init__(self, master, columns: Sequence[str], column_width=10,
                 height=160):
        super().__init__(master)
        self.columns = list(columns)
        self.column_width = column_width
        self._rows: List[List[tk.StringVar]] = []

        # Header row.
        header = ttk.Frame(self)
        header.pack(fill="x")
        for col in self.columns:
            ttk.Label(header, text=col, width=column_width,
                      font=("Segoe UI", 9, "bold")).pack(side="left", padx=1)
        ttk.Label(header, text="", width=4).pack(side="left")

        # Scrollable body.
        body_wrap = ttk.Frame(self)
        body_wrap.pack(fill="both", expand=True)
        self._canvas = tk.Canvas(body_wrap, height=height,
                                 highlightthickness=0)
        scrollbar = ttk.Scrollbar(body_wrap, orient="vertical",
                                  command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self._body = ttk.Frame(self._canvas)
        self._window = self._canvas.create_window((0, 0), window=self._body,
                                                  anchor="nw")
        self._body.bind("<Configure>", self._on_body_configure)

        ttk.Button(self, text="+ Add transition",
                   command=self.add_row).pack(anchor="w", pady=(4, 0))

    # -- scrolling glue ---------------------------------------------------- #
    def _on_body_configure(self, _event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    # -- row management ---------------------------------------------------- #
    def add_row(self, values: Sequence[str] = ()):
        row_frame = ttk.Frame(self._body)
        row_frame.pack(fill="x", pady=1)
        vars_: List[tk.StringVar] = []
        for i in range(len(self.columns)):
            var = tk.StringVar(value=values[i] if i < len(values) else "")
            ttk.Entry(row_frame, textvariable=var,
                      width=self.column_width).pack(side="left", padx=1)
            vars_.append(var)
        ttk.Button(row_frame, text="✕", width=3,
                   command=lambda: self._remove_row(row_frame, vars_)
                   ).pack(side="left", padx=2)
        self._rows.append(vars_)

    def _remove_row(self, row_frame, vars_):
        row_frame.destroy()
        self._rows.remove(vars_)

    def clear(self):
        for child in self._body.winfo_children():
            child.destroy()
        self._rows.clear()

    def get_rows(self) -> List[Tuple[str, ...]]:
        rows = []
        for vars_ in self._rows:
            values = tuple(v.get() for v in vars_)
            if any(val.strip() for val in values):  # skip fully blank rows
                rows.append(values)
        return rows

    def set_rows(self, rows: Sequence[Sequence[str]]):
        self.clear()
        for row in rows:
            self.add_row(row)
