"""Built-in DFA examples.

Each example is a plain dict whose keys match the DFA form fields. Transition
rows are ``(from, symbol, to)`` tuples for the transition table.
"""

EXAMPLES = [
    {
        "name": "Strings over {a,b} ending in 'a'",
        "states": "q0, q1",
        "alphabet": "a, b",
        "start": "q0",
        "accept": "q1",
        "transitions": [
            ("q0", "a", "q1"),
            ("q0", "b", "q0"),
            ("q1", "a", "q1"),
            ("q1", "b", "q0"),
        ],
    },
    {
        "name": "Even number of 0s over {0,1}",
        "states": "even, odd",
        "alphabet": "0, 1",
        "start": "even",
        "accept": "even",
        "transitions": [
            ("even", "0", "odd"),
            ("even", "1", "even"),
            ("odd", "0", "even"),
            ("odd", "1", "odd"),
        ],
    },
    {
        "name": "Contains the substring 'ab'",
        "states": "q0, q1, q2",
        "alphabet": "a, b",
        "start": "q0",
        "accept": "q2",
        "transitions": [
            ("q0", "a", "q1"),
            ("q0", "b", "q0"),
            ("q1", "a", "q1"),
            ("q1", "b", "q2"),
            ("q2", "a", "q2"),
            ("q2", "b", "q2"),
        ],
    },
]


def get_examples():
    return EXAMPLES
