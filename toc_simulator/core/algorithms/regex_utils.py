"""Regular-expression combinators used by state elimination.

These functions implement the *algebraic identities* of regular expressions so
the generated regex stays readable and actually demonstrates the theory instead
of producing a tangle of redundant operators:

* ``∅`` (EMPTY) is the empty language; ``ε`` (EPS) is the empty string.
* union(∅, R) = R,  concat(∅, R) = ∅,  concat(ε, R) = R,  star(∅) = star(ε) = ε

Parentheses are added only where precedence requires them (union binds loosest,
then concatenation, then star).
"""

EMPTY = "∅"
EPS = "ε"


def _top_level_alternation(regex: str) -> bool:
    """True if the regex has a union ('|') outside of any parentheses."""
    depth = 0
    for ch in regex:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "|" and depth == 0:
            return True
    return False


def _atomic(regex: str) -> bool:
    """True if the regex needs no parentheses before a '*' or concatenation."""
    if len(regex) == 1:
        return True
    if regex.startswith("(") and regex.endswith(")"):
        # Confirm the outer parens wrap the whole expression.
        depth = 0
        for i, ch in enumerate(regex):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and i != len(regex) - 1:
                    return False
        return True
    return False


def _wrap_for_concat(regex: str) -> str:
    return f"({regex})" if _top_level_alternation(regex) else regex


def union(r1: str, r2: str) -> str:
    if r1 == EMPTY:
        return r2
    if r2 == EMPTY:
        return r1
    if r1 == r2:
        return r1
    return f"{r1}|{r2}"


def concat(r1: str, r2: str) -> str:
    if r1 == EMPTY or r2 == EMPTY:
        return EMPTY
    if r1 == EPS:
        return r2
    if r2 == EPS:
        return r1
    return f"{_wrap_for_concat(r1)}{_wrap_for_concat(r2)}"


def star(regex: str) -> str:
    if regex in (EMPTY, EPS):
        return EPS
    return f"{regex}*" if _atomic(regex) else f"({regex})*"
