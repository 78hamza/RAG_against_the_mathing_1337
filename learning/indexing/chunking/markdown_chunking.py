from typing import List, Any, Tuple
import sys

class Chunker:
    def __init__(self, file_path: str, seps: list[str]) -> None:
        self.file_path: str = file_path
        self.data: List[str] = (
            self.get_data_lines.splitlines(keepends=True)
        )
        self.max_chunk_size: int = 2000
        self.raw_data: str = self.load_raw_data  # I need this one for the splitter
 
    @property
    def get_data_lines(self) -> str:
        try:
            with open(self.file_path, 'r') as f:
                d = f.read()
            return d
        except (PermissionError, FileNotFoundError, ValueError) as e:
            return "" # in this moment i will just returns an empty string maybe later i will use logs

    @property
    def load_raw_data(self) -> str:
        """
        Loads the raw data from the file path.

        Returns:
            A string of raw data loaded from the file.
        """
        try: 
            with open(self.file_path, 'r') as f:
                raw_data = f.read()
            return raw_data
        except (PermissionError, FileNotFoundError, ValueError) as e:
            return "" # in this moment i will just returns an empty string maybe later i will use logs
 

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

    def check_chunks_size(self, ) -> None:
        """
        Checks the chunk size for long chunks
        that exceed the max_chunk_size
        """
        chunks = self.markdown_chunk()

        for chunk in chunks:
            size = chunk[1] - chunk[0]
            if size > self.max_chunk_size:
                chunks.clear()
                chunks.extend(self.splitter(chunk))

    def splitter(
        self,
        chunk_range: Tuple[int, int],
        seps: list[str]
    ) -> list[Tuple[int, int]]:
        """
        The splitter for long chunks.

        Args:
            - chunk_ranges: A list of (start, end) ranges.
            - seps: A list of seperators.

        Return:
            A new updated list of chunk ranges
            respects the max_chunk_range.
        """
        size = chunk_range[1] - chunk_range[0]
        new_chunks: list[Tuple[int, int]] = []
        if (
            size <= self.max_chunk_size
            or
            not seps
        ):
            return []
        sep = seps.pop()
        # we add the len of the sep, 
        # because we include the sep in the previous chunk
        sep_index = (
            self.raw_data.find(sep, chunk_range[0], chunk_range[1])
            + len(sep)
        )
        # we split the ranges now
        
        return []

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
        print(f"chunk {ch} {i}:")
        text = data[ch[0]:ch[1]]
        print(text)
        print(len(text))
        print('\n')
    

def main():
    print("---------- Chunking Building ------------\n\n")
    file_path = sys.argv[1]
 
    chunker = Chunker(file_path)

    # markdown chunking
    res = chunker.markdown_chunk()

    data = get_data(file_path)
    test_chunking(res, data)

    return "program ends"

    
if __name__ == "__main__":
   main()
 