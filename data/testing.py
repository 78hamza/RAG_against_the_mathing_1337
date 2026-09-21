import os
import sys
from typing import Any


def list_files(src: str) -> None:
    res: list[str] = []

    files = os.listdir(src)
    for file in files:
        res.append(file)

    print(f"the method data type: {type(files)}")
    print(f"files: {res}")
    print(f"length -> {len(res)}")


# now we should learn how to read a subdict files all of them, i think i need to do some of condition
# if not i will need for a method to do so this to enm
def main():
    src = sys.argv[1]
    list_files(src)

main()
