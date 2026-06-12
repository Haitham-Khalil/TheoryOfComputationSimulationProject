"""Built-in examples for the GNFA / DFA-to-regex module.

The input is a DFA (same field layout as the DFA module); the module converts it
to a regular expression via state elimination.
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
]


def get_examples():
    return EXAMPLES
