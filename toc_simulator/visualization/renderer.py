"""Draw an automaton onto a Tkinter Canvas.

This is the *only* module that knows how to paint circles, arrows and labels.
Every module (DFA, NFA, GNFA, PDA, and a future Turing machine) feeds it the
same simple shape -- a list of ``(source, target, label)`` edges -- so there is
exactly one drawing implementation to maintain.
"""

import math
from typing import Iterable, List, Set, Tuple

from visualization.layout import compute_layout

NODE_RADIUS = 26
NODE_FILL = "#eef4ff"
NODE_OUTLINE = "#2b4a78"
ACCEPT_GAP = 5            # gap between the two circles of an accepting state
EDGE_COLOR = "#333333"
LABEL_COLOR = "#0a2540"
START_ARROW_LEN = 34
# A self-loop and its label are drawn above a state (see _draw_self_loop, whose
# label sits at cy - NODE_RADIUS * 2.6). This is the vertical space they need
# above the state's centre; the layout reserves it as the top margin so the
# loop on the topmost state is never clipped by the canvas edge.
SELF_LOOP_REACH = int(NODE_RADIUS * 2.6 + 18)


def draw_automaton(canvas, states: Iterable[str],
                   edges: List[Tuple[str, str, str]],
                   start_state: str, accept_states: Set[str]) -> None:
    """Render an automaton. ``edges`` is a list of ``(src, dst, label)``."""
    canvas.delete("all")
    states = list(states)
    width = max(int(canvas.winfo_width()), 400)
    height = max(int(canvas.winfo_height()), 300)

    positions = compute_layout(states, width, height, NODE_RADIUS,
                               top_margin=SELF_LOOP_REACH)
    if not positions:
        canvas.create_text(width / 2, height / 2,
                           text="(nothing to display)", fill="#888")
        return

    merged = _merge_edges(edges)
    pair_set = set(merged)

    for (src, dst), label in merged.items():
        if src not in positions or dst not in positions:
            continue
        if src == dst:
            _draw_self_loop(canvas, positions[src], label)
        else:
            curved = (dst, src) in pair_set  # reciprocal edge -> curve it
            _draw_edge(canvas, positions[src], positions[dst], label, curved)

    for state in states:
        _draw_state(canvas, positions[state], state,
                    state in accept_states)

    if start_state in positions:
        _draw_start_arrow(canvas, positions[start_state])


# --------------------------------------------------------------------------- #
# Edge handling
# --------------------------------------------------------------------------- #
def _merge_edges(edges):
    """Combine multiple labels on the same (src, dst) into one comma list."""
    merged = {}
    for src, dst, label in edges:
        merged.setdefault((src, dst), [])
        if label not in merged[(src, dst)]:
            merged[(src, dst)].append(label)
    return {key: ", ".join(labels) for key, labels in merged.items()}


def _boundary_point(center, toward, radius=NODE_RADIUS):
    """Point on a circle of `radius` around `center`, in the `toward` direction."""
    cx, cy = center
    tx, ty = toward
    angle = math.atan2(ty - cy, tx - cx)
    return cx + radius * math.cos(angle), cy + radius * math.sin(angle)


def _draw_edge(canvas, p_src, p_dst, label, curved):
    start = _boundary_point(p_src, p_dst)
    end = _boundary_point(p_dst, p_src)

    if not curved:
        canvas.create_line(*start, *end, arrow="last", fill=EDGE_COLOR,
                           width=1.6)
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        _draw_label(canvas, mx, my, label, p_src, p_dst)
        return

    # Curved edge: bow the line out perpendicular to its midpoint so reciprocal
    # edges don't overlap.
    mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy) or 1
    offset = 22
    ox, oy = -dy / length * offset, dx / length * offset
    ctrl = (mx + ox, my + oy)
    canvas.create_line(*start, *ctrl, *end, arrow="last", smooth=True,
                       fill=EDGE_COLOR, width=1.6)
    _draw_label(canvas, ctrl[0], ctrl[1], label, p_src, p_dst)


def _draw_self_loop(canvas, center, label):
    cx, cy = center
    r = NODE_RADIUS
    # A small loop sitting above the state.
    canvas.create_line(
        cx - r * 0.5, cy - r * 0.8,
        cx - r * 0.9, cy - r * 2.2,
        cx + r * 0.9, cy - r * 2.2,
        cx + r * 0.5, cy - r * 0.8,
        smooth=True, arrow="last", fill=EDGE_COLOR, width=1.6,
    )
    canvas.create_text(cx, cy - r * 2.6, text=label, fill=LABEL_COLOR,
                       font=("Segoe UI", 9, "bold"))


def _draw_label(canvas, x, y, label, p_src, p_dst):
    # Nudge the label slightly off the line for legibility.
    dx, dy = p_dst[0] - p_src[0], p_dst[1] - p_src[1]
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * 10, dx / length * 10
    canvas.create_text(x + nx, y + ny, text=label, fill=LABEL_COLOR,
                       font=("Segoe UI", 9, "bold"))


# --------------------------------------------------------------------------- #
# State handling
# --------------------------------------------------------------------------- #
def _draw_state(canvas, center, name, is_accept):
    cx, cy = center
    r = NODE_RADIUS
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                       fill=NODE_FILL, outline=NODE_OUTLINE, width=1.8)
    if is_accept:
        inner = r - ACCEPT_GAP
        canvas.create_oval(cx - inner, cy - inner, cx + inner, cy + inner,
                           outline=NODE_OUTLINE, width=1.5)
    canvas.create_text(cx, cy, text=name, fill=NODE_OUTLINE,
                       font=("Segoe UI", 9, "bold"))


def _draw_start_arrow(canvas, center):
    cx, cy = center
    canvas.create_line(cx - NODE_RADIUS - START_ARROW_LEN, cy,
                       cx - NODE_RADIUS, cy,
                       arrow="last", fill="#1a7f37", width=2.2)
