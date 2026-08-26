from typing import List, Any, Tuple
import sys

class Chunk:
    def __init__(self, file_path: str) -> None:
        self.file_path: str = file_path
        self.data: List[str] = (
            self.get_data_lines.splitlines(keepends=True)
        )
        self.max_chunk_size: int = 2000
 
    @property
    def get_data_lines(self) -> str:
        try:
            with open(self.file_path, 'r') as f:
                d = f.read()
            return d
        except (PermissionError, FileNotFoundError, ValueError) as e:
            return ""

    def is_header(self, line: str) -> bool:
        # todo:
            # we need to count how many of # in the line
            # we accept #, ## and ###
        if '#' not in line:
            return False

        dashes_len = len(line) - len(line.lstrip('#'))
        return not dashes_len > 3
 

    def check_fense(self, line: str) -> bool:
        return "```\n" in line or "```" in line


    def markdown_chunk(self) -> List[Tuple[int, int]]:
        """Returns a list of chunks with (start, end)."""
        chunks: list[tuple[int, int]] = []

        start_section = 0
        pos = 0
        is_fense = False
        for line in self.data:
            if self.check_fense(line):
                is_fense = not is_fense
            if (
                self.is_header(line)
                and
                pos > start_section
                and
                not is_fense
            ):
                chunks.append((start_section, pos))
                start_section = pos
            pos += len(line)

        chunks.append((start_section, pos))
        return chunks

    def python_chunk(self):
        pass


def get_data(file_path: str):
    with open(file_path , 'r') as f:
        data = f.read()
    return data


def test_chunking(chunks: list[tuple[int, int]], data: str) -> None:
    # for ch in chunks:
    #     raw = data[ch[0]:ch[1]]
    #     if raw[0] != "#" and raw[0] != "##":
    #         return False
    # print(data[0:2072])
    # return True
    for i, ch in enumerate(chunks, 1):
        print('\n')
        print(f"chunk {i}:")
        text = data[ch[0]:ch[1]]
        print(text)
        print(len(text))
        print('\n')
    

def main():
    print("---------- Chunking Building ------------\n\n")
    file_path = sys.argv[1]
    
    chunker = Chunk(file_path)

    # markdown chunking
    res = chunker.markdown_chunk()

    data = get_data(file_path)
    test_chunking(res, data)

    return "program ends"

    
if __name__ == "__main__":
   main()
 