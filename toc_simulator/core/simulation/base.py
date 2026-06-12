"""Shared result types for every simulator.

All simulators return a :class:`SimulationResult` containing an ordered list of
:class:`Step` records. The GUI's simulation panel is generic: it just reveals
``step.description`` lines one at a time and shows the final ``verdict``. This is
the seam that lets DFA, NFA and PDA share one simulation widget.
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Step:
    """One observable move in a simulation.

    ``description`` is the human-readable line shown in the trace.
    ``detail`` carries structured data (current state, stack, etc.) for callers
    that want more than the text.
    """

    description: str
    detail: Dict = field(default_factory=dict)


@dataclass
class SimulationResult:
    accepted: bool
    steps: List[Step]
    verdict: str
