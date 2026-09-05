from src.index.chunker.chunker_base import Chunker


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

    def get_candidate(
        self,
        span: tuple[int, int],
        text: str,
        sep: str
    ) -> list[int]:
        """
        candidate is a list of accepted cut points from the text
    
        Args:
            - span: the tuple of (start, end).
            - text: the raw text.
            - sep: the seperator string/char to cut from.
        """
        return super().get_candidate(span, text, sep)

    def splitter(
        self,
        span: tuple[int, int],
        text: str,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        return super().splitter(span, text, max_chunk_size, seps)

    def split_by_fixed_size(
        self,
        span: tuple[int, int],
        max_chunk_size: int
    ) -> list[tuple[int, int]]:
        return super().split_by_fixed_size(span, max_chunk_size)
       
    def recursive_splits(
        self,
        span: tuple[int, int],
        text: str,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        return super().recursive_splits(span, text, max_chunk_size, seps)

    def chunks(
        self,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        return super().chunks(max_chunk_size, seps)

 
if __name__ == "__main__":
    def check_spans_start_end(spans: list[tuple[int, int]]) -> bool:
        for i in range(len(spans) - 1):
            sp, next_sp = spans[i], spans[i + 1]
            if sp[1] != next_sp[0]:
                return False
        return True
       
    def check_spans_ranges(spans: list[tuple[int, int]],
        mcs: int) -> bool:
        for sp in spans:
            size = sp[1] - sp[0]
            if size > mcs:
                print(f"The mfs size: {size}")
                return False
        return True

    def get_the_max(spans):
        sizes = []
        for sp in spans:
            size = sp[1] - sp[0]
            sizes.append((size, sp))

        return max(sizes, key=lambda s: s[0])

    def get_longest_chunk(text, spans):
        chunk = get_the_max(spans)[1]
        return text[chunk[0]:chunk[1]]
 
    def main():
        print("---------- Chunking Building ------------\n\n")
        file_path = sys.argv[1]
        mcs = int(sys.argv[2])
        seps = ["\n\n", "\n", " "]
        chunker = PythonChunker(file_path)

        spans = chunker.chunks(
            mcs,
            seps
        )

        print("########## Let's start testing #########")

        print(f"spans: {spans}\n")
        print("------------------------------------------\n")

        print(f"Is the spans sizes valid for mcs {mcs}: {check_spans_ranges(spans, mcs)}")

        max_ch = get_the_max(spans)
        print(f"\nThe max size is: {max_ch}")

        # text = chunker.load_raw_data
        # print(f"The text of the highest chunk: {get_longest_chunk(text, spans)}")

        print("------------------------------------------\n")

        print(f"Is the spans start end correct sequencied: {check_spans_start_end(spans)}")
        
        print("\n\nLet's see for python chunking")
    
        
    main()

# if __name__ == "__main__":
#     try:
#         file_path = sys.argv[1]
#         max_chunk_size = int(sys.argv[2])

#         chunker = PythonChunker(file_path)
        

#         spans = chunker.document_specific_splitter()

#         txts = check_spans(spans, chunker.raw_data)
        
#         for i in range(10):
#             sp = spans[i]
#             txt = txts.get(sp, "")
#             print(f"span: ({sp}) ->\n{txt}")
            


#     except Exception as e:
#         print(e)