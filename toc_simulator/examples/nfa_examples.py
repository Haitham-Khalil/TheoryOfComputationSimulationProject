"""Built-in NFA examples (transition rows are ``(from, symbol, to)``).

Leave the symbol blank, or type ``eps``/``ε``, for an epsilon transition.
"""

EXAMPLES = [
    {
        "name": "Ends with 'ab' (nondeterministic)",
        "states": "q0, q1, q2",
        "alphabet": "a, b",
        "start": "q0",
        "accept": "q2",
        "transitions": [
            ("q0", "a", "q0"),
            ("q0", "b", "q0"),
            ("q0", "a", "q1"),
            ("q1", "b", "q2"),
        ],
    },
    {
        "name": "a*b* using an epsilon transition",
        "states": "q0, q1",
        "alphabet": "a, b",
        "start": "q0",
        "accept": "q1",
        "transitions": [
            ("q0", "a", "q0"),
            ("q0", "ε", "q1"),
            ("q1", "b", "q1"),
        ],
    },
    {
        "name": "(a|b)* a (a|b)  — third symbol from end is 'a'",
        "states": "q0, q1, q2, q3",
        "alphabet": "a, b",
        "start": "q0",
        "accept": "q3",
        "transitions": [
            ("q0", "a", "q0"),
            ("q0", "b", "q0"),
            ("q0", "a", "q1"),
            ("q1", "a", "q2"),
            ("q1", "b", "q2"),
            ("q2", "a", "q3"),
            ("q2", "b", "q3"),
        ],
    },
]


def get_examples():
    return EXAMPLES
