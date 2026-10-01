import ast
from typing import Any


source = """
class Hamza:
    def __init__(self):
        pass

def test(a: int, b: int) -> None:
    print(a + b)

x = 10 + 13
"""


def parse(source: str) -> Any:
    return ast.parse(source)

def dump_shit(tree: ast.Module) -> Any:
    return ast.dump(tree, indent=4)


tree = parse(source)
print(dump_shit(tree))
