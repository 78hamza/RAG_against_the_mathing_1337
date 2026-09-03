from src.index.chunker import Chunker


import sys


class PythonChunker(Chunker):
    def __init__(self, file_path: str) -> None:
        super().__init__(file_path)

    def is_boundary(self, line: str) -> bool:
        """
        Checking if line valid

        Args:
            - line: the line to process and validate.
        
        Returns:
            boolean: True if line respects the boundaries and False otherwise
        """
        stripped = line.lstrip()
        class_line: bool = stripped.startswith('class ')
        def_line: bool = stripped.startswith(('def ', 'async def '))

        return (class_line or def_line)

    def is_decorator(self, line: str) -> bool:
        """check if the line is a decorator."""
        stripped = line.lstrip()
        return stripped.startswith('@')

    def document_structure_based_splitter(
        self
    ) -> list[tuple[int, int]]:
        """we cut by this specific boundaries:

        - top level class, top level def and methods inside the classes
        - a boundary line starts (after its indent) with def,
        async def or class.
        - so the stop or hte end is next indent <= previous
        cutted indent blank lines belong to hte the block taht proceed them.
        - decorators are attached to hte definition below then when we find
        a def/class we go one step backword and any
        line start with @ we start the chunk there.
        - module level code (imports, logger, constants...)
        before teh first definition they are isolated chunks.

        Returns:
            A list of tuples (start, end) spans.
        """
        spans: list[tuple[int, int]] = []

        start_section = 0
        decorators: list[int] = []  # stack the decorators lmao
        pos = 0
        for line in self.data:
            if self.is_decorator(line):
                decorators.append(pos)
            if (
                self.is_boundary(line)
                and
                pos > start_section
            ):
                if decorators:
                    pending_pos = decorators[0]
                    spans.append((start_section, pending_pos))
                    start_section = pending_pos
                    decorators.clear()  # for later usage
                else:
                    spans.append((start_section, pos)) 
                    start_section = pos
            pos += len(line)

        spans.append((start_section, pos))
        return spans

    def recursive_splitter(self)

    

def check_spans(spans: list[tuple[int, int]], text: str) -> dict[tuple[int, int], str]:
    res: dict[tuple[int, int], str] = {}

    for sp in spans:
        txt = text[sp[0]:sp[1]]
        res[sp] = txt

    return res



if __name__ == "__main__":
    try:
        file_path = sys.argv[1]
        max_chunk_size = int(sys.argv[2])

        chunker = PythonChunker(file_path)
        

        spans = chunker.document_specific_splitter()

        txts = check_spans(spans, chunker.raw_data)
        
        for i in range(10):
            sp = spans[i]
            txt = txts.get(sp, "")
            print(f"span: ({sp}) ->\n{txt}")
            


    except Exception as e:
        print(e)