"""State placement for automaton diagrams.

Pure geometry, no Tkinter: it just returns ``{state: (x, y)}``. Keeping layout
separate from drawing means the layout can be improved later without touching
the renderer.

States are placed evenly around a circle, which keeps edges readable for the
small automata used in coursework.
"""

import math
from typing import Dict, Iterable, Tuple


def compute_layout(states: Iterable[str], width: int, height: int,
                   node_radius: int = 26, top_margin: int = None,
                   side_margin: int = None,
                   bottom_margin: int = None) -> Dict[str, Tuple[float, float]]:
    """Place states evenly on a circle, centred in the canvas.

    The margins are the minimum distance kept between a *state's centre* and each
    canvas edge. They can differ per side because decorations have different
    reach: self-loops and their labels extend well above a state, so the renderer
    passes a larger ``top_margin`` to keep them on-canvas. Defaults leave room
    for the node circle, edge labels and the start arrow.
    """
    states = list(states)
    positions: Dict[str, Tuple[float, float]] = {}
    if not states:
        return positions

    default = node_radius + 40
    top = default if top_margin is None else top_margin
    side = default if side_margin is None else side_margin
    bottom = default if bottom_margin is None else bottom_margin

    cx, cy = width / 2, height / 2

    if len(states) == 1:
        positions[states[0]] = (cx, cy)
        return positions

    # The ring radius is the largest that respects every margin, so the circle
    # (and the decorations around each state) always fits inside the canvas.
    ring = min(cx - side, width - cx - side, cy - top, height - cy - bottom)
    ring = max(60, ring)
    n = len(states)
    for index, state in enumerate(states):
        angle = 2 * math.pi * index / n - math.pi / 2  # start at the top
        x = cx + ring * math.cos(angle)
        y = cy + ring * math.sin(angle)
        positions[state] = (x, y)
    return positions
