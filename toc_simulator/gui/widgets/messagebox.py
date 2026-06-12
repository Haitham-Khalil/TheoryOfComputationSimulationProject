"""Thin wrappers around tkinter.messagebox.

Centralising these means every module reports errors and results the same way,
and the ValidationError-to-popup path lives in one place.
"""

from tkinter import messagebox


def show_error(message: str, title: str = "Invalid input") -> None:
    messagebox.showerror(title, message)


def show_info(message: str, title: str = "Result") -> None:
    messagebox.showinfo(title, message)
