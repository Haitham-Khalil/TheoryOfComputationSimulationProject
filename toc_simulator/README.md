# Theory of Computation Simulator

A desktop application (Python + Tkinter) for exploring core Theory of
Computation models: **DFA**, **NFA**, **GNFA (DFA → regex)** and **PDA**. It
focuses on correctness and educational value: define automata through forms,
visualize them on a canvas, validate them, and run step-by-step simulations.

## Running

Requires Python 3.8+ (Tkinter ships with the standard CPython installer). From
this `toc_simulator` directory:

```bash
python main.py
```

## Running the tests

The core logic is pure Python (no Tkinter), so it is unit-tested directly:

```bash
python -m unittest discover -s tests
```

## Modules

| Module | What it does |
|--------|--------------|
| **DFA**  | Define, visualize, validate, and simulate a DFA step by step. |
| **NFA**  | Same, with epsilon transitions, plus **NFA → DFA** via subset construction. |
| **GNFA** | Convert a DFA to a regular expression by **state elimination**, showing every step. |
| **PDA**  | Simulate a pushdown automaton with **final-state** and **empty-stack** acceptance. |
| **Turing Machine** | Step-by-step **unary / binary / decimal addition** with a live tape visualization. |

Each module has built-in examples (top-right "Load example") that populate the
form and are immediately runnable.

## Architecture

The project is strictly layered; the GUI depends on the core, never the reverse.

```
core/            Pure logic — models, validation, simulation, algorithms
visualization/   Tkinter-canvas layout + rendering (one renderer for all)
gui/             Tkinter views and reusable widgets
examples/        Built-in example data
tests/           Pure-core unit tests
```

### Key design choices

* **One renderer** (`visualization/renderer.py`) draws every automaton graph
  from a simple `(source, target, label)` edge list; `tape_renderer.py` is its
  Turing-machine counterpart for tape cells.
* **One simulation panel** drives DFA/NFA/PDA/TM step-by-step traces (and
  notifies the TM view per step to animate the tape).
* **One base view** (`gui/base_view.py`) provides the shared screen layout; each
  module view only adds its specific fields.
* **Validation is the choke point**: no algorithm ever receives a model that
  has not passed validation, so invalid input produces a friendly popup rather
  than a crash.

### Turing Machine module

Rather than three separate machines, there is **one reusable TM engine**
(`core/simulation/tm_sim.py`) over a generic `Tape` (`core/turing/tape.py`), and
the addition machines are *generated*:

* `build_unary_addition()` — a small dedicated machine.
* `build_positional_addition(base)` — **one** generator shared by binary
  (`base=2`) and decimal (`base=10`).

New operations are added by appending a single `TMMode` to the registry in
`core/turing/modes.py` — no engine or GUI change needed. The same extension
pattern (`MODULES` in `gui/app.py`) is how the TM module itself was added without
touching DFA/NFA/GNFA/PDA.

## Conventions

* Epsilon is the symbol `ε`; in forms you may leave a symbol blank or type
  `eps`.
* PDA push strings are **top-first**: the leftmost symbol becomes the new top of
  the stack. An epsilon push pushes nothing.
```
