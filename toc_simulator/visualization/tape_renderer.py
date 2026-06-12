"""Draw a Turing-machine tape configuration onto a Tkinter Canvas.

Parallels ``renderer.py`` (which draws automaton graphs): a small, focused
module that is the only place tape-cell drawing lives. It takes a step's
``detail`` snapshot -- ``cells``, ``head``, ``min``/``max``, ``blank``, ``state``
-- and renders cells as boxes with the head cell highlighted, keeping the head
centred so it is always visible regardless of tape length.
"""

CELL_W = 40
CELL_H = 46
HEAD_FILL = "#ffe9a8"
HEAD_OUTLINE = "#b3261e"
CELL_FILL = "#eef4ff"
CELL_OUTLINE = "#2b4a78"
TEXT_COLOR = "#0a2540"
BLANK_GLYPH = "⊔"


def draw_tape(canvas, detail) -> None:
    canvas.delete("all")
    width = max(int(canvas.winfo_width()), 400)
    height = max(int(canvas.winfo_height()), 200)

    cells = detail["cells"]
    head = detail["head"]
    blank = detail["blank"]

    indices = list(cells) + [head, detail["min"], detail["max"]]
    lo = min(indices) - 1
    hi = max(indices) + 1

    cy = height / 2 + 6
    # Centre the head cell horizontally so it never scrolls off-screen.
    cx = width / 2
    start_x = cx - (head - lo) * CELL_W - CELL_W / 2

    canvas.create_text(
        12, 16, anchor="w",
        text=f"Step {detail['step']}    State: {detail['state']}",
        font=("Segoe UI", 11, "bold"), fill=TEXT_COLOR)

    for index in range(lo, hi + 1):
        x = start_x + (index - lo) * CELL_W
        symbol = cells.get(index, blank)
        is_head = index == head
        canvas.create_rectangle(
            x, cy - CELL_H / 2, x + CELL_W, cy + CELL_H / 2,
            fill=HEAD_FILL if is_head else CELL_FILL,
            outline=HEAD_OUTLINE if is_head else CELL_OUTLINE,
            width=2.4 if is_head else 1.2)
        glyph = BLANK_GLYPH if symbol == blank else symbol
        canvas.create_text(x + CELL_W / 2, cy, text=glyph,
                           font=("Consolas", 15, "bold"), fill=TEXT_COLOR)

    # Head pointer above the head cell.
    hx = start_x + (head - lo) * CELL_W + CELL_W / 2
    top = cy - CELL_H / 2
    canvas.create_polygon(hx - 8, top - 16, hx + 8, top - 16, hx, top - 3,
                          fill=HEAD_OUTLINE)
    canvas.create_text(hx, top - 24, text="head", font=("Segoe UI", 8),
                       fill=HEAD_OUTLINE)
