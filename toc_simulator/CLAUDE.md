# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Run all commands from the `toc_simulator/` directory (it is the package root; imports are absolute, rooted at `core`, `gui`, `visualization`, `examples`, `tests`).

```bash
python main.py                                   # launch the GUI app
python -m unittest discover -s tests             # run all tests
python -m unittest tests.test_tm_sim             # run one test module
python -m unittest tests.test_tm_sim.TestBinaryAddition.test_binary_exhaustive  # one test
```

Requires Python 3.8+ with Tkinter (ships with the standard CPython installer). There is no build step, linter config, or third-party dependency — pure standard library.

## Architecture

Strictly layered, one-way dependency: **`gui/` → `core/`**. The `core/` layer (and `visualization/layout.py`) has **zero Tkinter imports** — this is what makes the logic unit-testable without a display. Do not introduce GUI imports into `core/`.

```
core/           Pure logic: models, validation, simulation, algorithms, turing/
visualization/  Tkinter-canvas layout + rendering (graph renderer + tape renderer)
gui/            Tkinter views (one per module) + reusable widgets
examples/       Built-in example data (each exposes get_examples())
tests/          Pure-core unit tests
```

### The reuse seams (read these before adding a module)

Five abstractions let DFA / NFA / GNFA / PDA / TM share most code. Respect them rather than duplicating:

1. **`core/simulation/base.py`** — every simulator returns a `SimulationResult(accepted, steps, verdict)` where each `Step` has a `description` (text shown in the trace) and a `detail` dict (structured data for visualizations). This is the contract between any simulator and the GUI panel.

2. **`gui/base_view.py` — `BaseView`** — builds the entire shared screen (top bar, left definition form, right canvas, bottom panel) and the validate/visualize/load-example flow. A module view is a subclass filling in hooks: `build_form`, `build_bottom`, `collect_model`, `validate_model`, `get_edges`, `load_example`. `build_valid_model()` is the **single choke point** that collects + validates and shows an error popup on `ValidationError` — no algorithm ever receives an unvalidated model, which is why the app never crashes on bad input.

3. **`gui/widgets/simulation_panel.py` — `SimulationPanel`** — one generic input/Run/Step/Reset/trace widget driven by a single `on_simulate(text) -> SimulationResult` callback. The optional `on_step_change` callback fires with the currently-revealed `Step` (or `None` on reset) so a view can drive an external visualization (the TM tape uses this).

4. **`visualization/renderer.py` — `draw_automaton`** — one renderer for all graph-based automata, fed a simple `(source, target, label)` edge list (each view's `get_edges` produces these). `layout.py` is pure geometry (circular layout with per-side margins). `tape_renderer.py` is the TM's counterpart, fed the `Step.detail` dict.

5. **`gui/app.py` — `MODULES`** — adding a module = one `(label, ViewClass)` entry here. Nothing else in `app.py` changes.

### Validation

All validators live in `core/validation.py`, use the `_require(condition, message)` helper, **stop at the first error**, and raise `ValidationError` (defined in `core/errors.py`, alongside `SimulationError`). The GUI catches these. When adding a model, add a `validate_*` and call it from the view's `validate_model` hook.

### Finite-automata form sharing

DFA/NFA/GNFA views share `gui/fa_form.py` — `FiniteAutomatonForm(allow_epsilon=...)`. Note: DFA determinism is enforced at parse time in `read_dfa_transitions()` (it raises on a duplicate `(state, symbol)` **before** the dict silently collapses it) — not in `validate_dfa`'s loop alone.

### Turing Machine design (the anti-duplication core)

There are **not** three TM implementations. There is one engine and the addition machines are *generated*:

- `core/turing/tape.py` — one generic dict-backed `Tape` (stores only non-blank cells, grows freely in both directions, so a final carry just writes a new most-significant cell with no shifting).
- `core/simulation/tm_sim.py` — one generic `simulate_tm(tm, input)` engine over the `TuringMachine` model.
- `core/turing/builders.py` — `build_unary_addition()` (small dedicated machine) and **`build_positional_addition(base)`** — a *single* generator shared by binary (`base=2`) and decimal (`base=10`). It marks processed result digits with Unicode subscript "done" digits (`₀–₉`) to keep column alignment, converting them back in a final sweep.
- `core/turing/modes.py` — the `TMMode` registry (`TM_MODES`, `get_mode(key)`). **Adding a new TM operation = one `TMMode` entry** referencing a builder; no engine, GUI, or validation change needed.

The positional adder is verified by comparing against Python arithmetic over many inputs (`tests/test_tm_sim.py` runs binary exhaustively 0–31 and a decimal sweep). When touching `builders.py`, keep these tests green — the algorithm is subtle.

## Conventions

- Epsilon is the symbol `ε` (`EPSILON` in `core/models.py`); in finite-automaton forms a blank or `eps`/`λ`/etc. (`EPSILON_INPUTS`) is accepted.
- PDA push strings are **top-first**: leftmost symbol becomes the new stack top; an epsilon push pushes nothing.
- Models (`core/models.py`) are pure dataclasses — no GUI, no algorithm logic.
