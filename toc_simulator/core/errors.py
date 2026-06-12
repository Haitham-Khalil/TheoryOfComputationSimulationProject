"""Custom exceptions for the Theory of Computation Simulator.

Keeping these in one tiny module means every layer can raise/catch the same
exception types without creating circular imports.
"""


class ValidationError(Exception):
    """Raised when an automaton definition is malformed or inconsistent.

    The message is always user-friendly: it is shown directly in a popup.
    """


class SimulationError(Exception):
    """Raised when a simulation cannot proceed for an internal reason
    (as opposed to a normal 'rejected' result, which is not an error)."""
