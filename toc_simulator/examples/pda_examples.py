"""Built-in PDA examples.

Transition rows are ``(from, input, pop, to, push)``. Use blank or ``eps``/``ε``
for epsilon in the input/pop/push columns. Push strings are top-first: the
leftmost symbol becomes the new top of the stack.
"""

EXAMPLES = [
    {
        "name": "a^n b^n  (accept by final state)",
        "states": "q0, q1, qacc",
        "alphabet": "a, b",
        "stack_alphabet": "Z, A",
        "start": "q0",
        "initial_stack": "Z",
        "accept": "qacc",
        "mode": "final",
        "transitions": [
            ("q0", "a", "Z", "q0", "AZ"),
            ("q0", "a", "A", "q0", "AA"),
            ("q0", "ε", "Z", "qacc", "Z"),
            ("q0", "b", "A", "q1", "ε"),
            ("q1", "b", "A", "q1", "ε"),
            ("q1", "ε", "Z", "qacc", "Z"),
        ],
    },
    {
        "name": "a^n b^n  (accept by empty stack)",
        "states": "q0, q1",
        "alphabet": "a, b",
        "stack_alphabet": "Z, A",
        "start": "q0",
        "initial_stack": "Z",
        "accept": "",
        "mode": "empty",
        "transitions": [
            ("q0", "a", "Z", "q0", "AZ"),
            ("q0", "a", "A", "q0", "AA"),
            ("q0", "ε", "Z", "q1", "ε"),
            ("q0", "b", "A", "q1", "ε"),
            ("q1", "b", "A", "q1", "ε"),
            ("q1", "ε", "Z", "q1", "ε"),
        ],
    },
    {
        "name": "Balanced parentheses (accept by empty stack)",
        "states": "q0",
        "alphabet": "(, )",
        "stack_alphabet": "Z, X",
        "start": "q0",
        "initial_stack": "Z",
        "accept": "",
        "mode": "empty",
        "transitions": [
            ("q0", "(", "Z", "q0", "XZ"),
            ("q0", "(", "X", "q0", "XX"),
            ("q0", ")", "X", "q0", "ε"),
            ("q0", "ε", "Z", "q0", "ε"),
        ],
    },
]


def get_examples():
    return EXAMPLES
