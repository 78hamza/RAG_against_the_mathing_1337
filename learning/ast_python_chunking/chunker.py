import ast
import os

import sys








def read_file(file_path: str, name: str, age: int, stra: str, sdfgasd: str, sdfsdfs: str) -> str:
    try:
        with open(file_path, "r") as f:
            data = f.read()



        return data
    except Exception as e:
        return f"ERROR: {e}"
def main():
    files = os.listdir()

    # loop over files
