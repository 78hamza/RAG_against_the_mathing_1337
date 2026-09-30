import ast
from typing import Any


def parse(data: str) -> Any:
    return ast.parse(data)

def main():
    import sys

    file_path = sys.argv[1]
    with open(file_path, 'r') as f:
        data = f.read()

    print(parse(data)._fields[0])


if __name__ == "__main__":
    main()
