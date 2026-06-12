"""Small reusable form widgets shared by every module view."""

import tkinter as tk
from tkinter import ttk


class LabeledEntry(ttk.Frame):
    """A label above a single-line entry, with get/set helpers."""

    def __init__(self, master, label, width=28, hint=""):
        super().__init__(master)
        ttk.Label(self, text=label).pack(anchor="w")
        self.var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.var, width=width)
        self.entry.pack(anchor="w", fill="x")
        if hint:
            ttk.Label(self, text=hint, foreground="#777",
                      font=("Segoe UI", 8)).pack(anchor="w")

    def get(self) -> str:
        return self.var.get()

    def set(self, value: str) -> None:
        self.var.set(value)


def section_label(master, text):
    return ttk.Label(master, text=text, font=("Segoe UI", 10, "bold"))
