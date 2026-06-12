"""Built-in Turing-machine examples.

Each example names a mode and an input expression. Loading one selects the mode
and fills the input field.
"""

EXAMPLES = [
    {"name": "Unary: 111 + 11", "mode": "unary", "input": "111+11"},
    {"name": "Unary: 11111 + 111", "mode": "unary", "input": "11111+111"},
    {"name": "Binary: 101 + 11", "mode": "binary", "input": "101+11"},
    {"name": "Binary: 1111 + 1", "mode": "binary", "input": "1111+1"},
    {"name": "Decimal: 123 + 456", "mode": "decimal", "input": "123+456"},
    {"name": "Decimal: 99 + 1", "mode": "decimal", "input": "99+1"},
]


def get_examples():
    return EXAMPLES
