"""A single, reusable Turing-machine tape.

Cells are stored in a ``dict`` keyed by integer index, so the tape grows freely
in **both** directions with no shifting or re-indexing. That matters for
addition: a final carry is written into a blank cell to the *left* of the input,
which a list-backed tape could not do without expensive re-indexing.

The same ``Tape`` is used by the engine for execution and by the GUI (via step
snapshots) for visualization, so there is only one tape representation to
maintain.
"""

from typing import Dict, List, Tuple


class Tape:
    def __init__(self, initial: str, blank: str, head: int = 0):
        self.blank = blank
        self.head = head
        self.cells: Dict[int, str] = {
            i: ch for i, ch in enumerate(initial) if ch != blank
        }
        # Track the written span for display/result extraction.
        self.min_index = 0
        self.max_index = max(len(initial) - 1, 0)

    def read(self) -> str:
        return self.cells.get(self.head, self.blank)

    def write(self, symbol: str) -> None:
        if symbol == self.blank:
            self.cells.pop(self.head, None)
        else:
            self.cells[self.head] = symbol
        self.min_index = min(self.min_index, self.head)
        self.max_index = max(self.max_index, self.head)

    def move(self, direction: str) -> None:
        if direction == "L":
            self.head -= 1
        elif direction == "R":
            self.head += 1
        # 'S' (stay) leaves the head where it is.
        self.min_index = min(self.min_index, self.head)
        self.max_index = max(self.max_index, self.head)

    def window(self) -> Tuple[int, int]:
        """Inclusive ``(low, high)`` index range covering all content and the
        head, padded by one blank cell on each side for display."""
        lo = min(self.min_index, self.head,
                 min(self.cells, default=self.head)) - 1
        hi = max(self.max_index, self.head,
                 max(self.cells, default=self.head)) + 1
        return lo, hi

    def cells_in(self, lo: int, hi: int) -> List[Tuple[int, str]]:
        return [(i, self.cells.get(i, self.blank)) for i in range(lo, hi + 1)]

    def contents(self) -> str:
        """The written region as a string, with edge blanks trimmed."""
        if not self.cells:
            return ""
        lo, hi = min(self.cells), max(self.cells)
        return "".join(self.cells.get(i, self.blank) for i in range(lo, hi + 1))

    def __str__(self) -> str:
        return self.contents()
