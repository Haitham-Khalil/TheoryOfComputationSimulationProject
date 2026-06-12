"""Pure helpers for turning raw form text into clean model data.

Kept in the core layer (no Tkinter) so the same parsing rules apply whether a
model comes from the GUI, a built-in example, or a unit test.
"""

from typing import List

from core.models import EPSILON, EPSILON_INPUTS


def split_list(text: str) -> List[str]:
    """Split a comma/whitespace separated field into clean tokens.

    ``"q0, q1 ,q2"`` -> ``["q0", "q1", "q2"]``. Empty tokens are dropped and
    order is preserved (so example states keep a sensible layout order).
    """
    if not text:
        return []
    raw = text.replace(";", ",").split(",")
    result = []
    for token in raw:
        token = token.strip()
        if token and token not in result:
            result.append(token)
    return result


def normalize_symbol(text: str, *, allow_epsilon: bool) -> str:
    """Normalize a single transition symbol.

    When ``allow_epsilon`` is True, blank/``eps``/``ε`` etc. collapse to
    :data:`EPSILON`. When False (e.g. DFA input symbols), the raw stripped text
    is returned and emptiness is left for the validator to reject.
    """
    token = text.strip()
    if allow_epsilon and token.lower() in EPSILON_INPUTS:
        return EPSILON
    return token
