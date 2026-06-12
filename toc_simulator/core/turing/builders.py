"""Generators that *build* addition Turing machines into the shared
:class:`TuringMachine` model.

The whole point of this module is to avoid three hand-written machines:

* :func:`build_unary_addition` is a tiny dedicated machine.
* :func:`build_positional_addition` is **one** generator parameterized by
  ``base``; binary (base 2) and decimal (base 10) are the same code with a
  different base and digit set.

Tape conventions for the positional adder
-----------------------------------------
* blank ``_``; separator ``+``; input is ``A+B`` with most-significant digit
  first.
* "plain" digits are the input/unprocessed digits ``0..base-1``.
* a computed result digit is written as a "done" digit (a Unicode subscript),
  which keeps every cell a single display column while distinguishing processed
  result digits from unprocessed input digits. A final cleanup pass turns the
  subscripts back into ordinary digits and erases the ``+``.

The algorithm processes columns least-significant-first, shuttling one B digit
at a time left to the aligned A digit, carrying in the state. Because the tape
grows freely leftwards, a final carry simply writes a new most-significant digit
into a blank cell -- no shifting required.
"""

from core.models import TuringMachine

BLANK = "_"
SEPARATOR = "+"
PLAIN_DIGITS = "0123456789"
DONE_DIGITS = "₀₁₂₃₄₅₆₇₈₉"  # subscript 0-9, U+2080..U+2089
ACCEPT = "ACCEPT"


class _Builder:
    """Small helper to accumulate transitions and the implied state set."""

    def __init__(self):
        self.transitions = {}

    def add(self, state, read, next_state, write, move):
        self.transitions[(state, read)] = (next_state, write, move)

    def states(self):
        found = {ACCEPT}
        for (state, _), (nxt, _, _) in self.transitions.items():
            found.add(state)
            found.add(nxt)
        return found


def build_unary_addition() -> TuringMachine:
    """Unary addition: ``111+11`` -> ``11111``.

    Replace the ``+`` with a ``1`` (joining the blocks, giving one extra mark),
    then erase a single trailing ``1``.
    """
    b = _Builder()
    one, blank, plus = "1", BLANK, SEPARATOR

    b.add("u_find", one, "u_find", one, "R")
    b.add("u_find", plus, "u_toend", one, "R")     # '+' becomes '1'
    b.add("u_toend", one, "u_toend", one, "R")
    b.add("u_toend", blank, "u_erase", blank, "L")
    b.add("u_erase", one, ACCEPT, blank, "S")      # drop one trailing '1'

    return TuringMachine(
        states=b.states(),
        input_alphabet={one, plus},
        tape_alphabet={one, plus, blank},
        blank=blank,
        start_state="u_find",
        accept_states={ACCEPT},
        transitions=b.transitions,
    )


def build_positional_addition(base: int) -> TuringMachine:
    """Build a single-tape adder for the given ``base`` (2 = binary, 10 = decimal)."""
    plain = PLAIN_DIGITS[:base]
    done = DONE_DIGITS[:base]
    b = _Builder()

    def seekR(c):
        return f"seekR{c}"

    def grabB(c):
        return f"grabB{c}"

    def toAR(d, c):
        return f"toAR_{d}_{c}"

    def toAL(d, c):
        return f"toAL_{d}_{c}"

    non_blank = list(plain) + list(done) + [SEPARATOR]

    for c in (0, 1):
        # SEEK_RIGHT: run to the right end, then step back onto the rightmost
        # non-blank cell (the rightmost remaining B digit, or '+').
        for s in non_blank:
            b.add(seekR(c), s, seekR(c), s, "R")
        b.add(seekR(c), BLANK, grabB(c), BLANK, "L")

        # GRAB_B: pick up the rightmost B digit (erasing it), or detect B empty.
        for d in range(base):
            b.add(grabB(c), plain[d], toAR(d, c), BLANK, "L")
        if c == 0:
            b.add(grabB(0), SEPARATOR, "gotoL", SEPARATOR, "L")
        else:
            b.add(grabB(1), SEPARATOR, "finCarry", SEPARATOR, "L")

        # TO_A_RIGHT: walk left through the B area to the separator.
        for d in range(base):
            for s in list(plain) + [BLANK]:
                b.add(toAR(d, c), s, toAR(d, c), s, "L")
            b.add(toAR(d, c), SEPARATOR, toAL(d, c), SEPARATOR, "L")

        # TO_A_LEFT: skip processed (done) digits, then add into the rightmost
        # unprocessed A digit (or a blank cell if A is exhausted).
        for d in range(base):
            for s in done:
                b.add(toAL(d, c), s, toAL(d, c), s, "L")
            for a in range(base):
                total = a + d + c
                b.add(toAL(d, c), plain[a],
                      seekR(total // base), done[total % base], "R")
            total = d + c
            b.add(toAL(d, c), BLANK,
                  seekR(total // base), done[total % base], "R")

    # FINISH_CARRY: B is empty and a carry remains; ripple it through the
    # remaining A digits (kept plain), extending left if needed.
    for s in done:
        b.add("finCarry", s, "finCarry", s, "L")
    for a in range(base):
        total = a + 1
        nxt = "gotoL" if total < base else "finCarry"
        b.add("finCarry", plain[a], nxt, plain[total % base], "L")
    b.add("finCarry", BLANK, "gotoL", plain[1], "L")

    # GOTO_LEFT: travel to the left edge of all content, then sweep right.
    for s in list(plain) + list(done) + [SEPARATOR]:
        b.add("gotoL", s, "gotoL", s, "L")
    b.add("gotoL", BLANK, "sweep", BLANK, "R")

    # SWEEP: turn done digits back into plain digits, erase '+', accept.
    for s in done:
        b.add("sweep", s, "sweep", plain[done.index(s)], "R")
    for s in plain:
        b.add("sweep", s, "sweep", s, "R")
    b.add("sweep", SEPARATOR, ACCEPT, BLANK, "S")
    b.add("sweep", BLANK, ACCEPT, BLANK, "S")

    return TuringMachine(
        states=b.states(),
        input_alphabet=set(plain) | {SEPARATOR},
        tape_alphabet=set(plain) | set(done) | {SEPARATOR, BLANK},
        blank=BLANK,
        start_state=seekR(0),
        accept_states={ACCEPT},
        transitions=b.transitions,
    )
