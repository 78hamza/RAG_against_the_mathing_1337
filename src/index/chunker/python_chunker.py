from src.index.chunker.chunker_base import Chunker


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
            span: the tuple of (start, end).
            text: the raw text.
            sep: the seperator string/char to cut from.
        """
        return super().get_candidate(span, text, sep)

    def splitter(
        self,
        span: tuple[int, int],
        text: str,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        """
        The splitter for long chunks, using the recursive character
        text splitter technique.

        Args:
            chunk_ranges: A list of (start, end) ranges.
            max_chunk_size: the max chunk size of a single chunk.
            seps: A list of seperators.

        Return:
            A new updated list of chunk ranges
            respects the max_chunk_range.
        """
        return super().splitter(span, text, max_chunk_size, seps)

    def split_by_fixed_size(
        self,
        span: tuple[int, int],
        max_chunk_size: int
    ) -> list[tuple[int, int]]:
        """
        The fall back function if the separators list is empty
        we fall back to fixed cutting size.

        Args:
            span: the tuple of (start, end).
            max_chunk_size: the max chunk size.

        Returns:
            A list of spans.
        """
        return super().split_by_fixed_size(span, max_chunk_size)
       
    def recursive_splits(
        self,
        span: tuple[int, int],
        text: str,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        """
        The actually recusion function for the recursion text
        character spliting mechanism

        Args:
            span: the tuple of (start, end).
            text: the raw text data.
            max_chunk_size: the max chunk size.
            seps: the list of separators.
        """
        return super().recursive_splits(span, text, max_chunk_size, seps)

    def chunks(
        self,
        max_chunk_size: int,
        seps: list[str]
    ) -> list[tuple[int, int]]:
        """
        The markdown chunker, I combine two different approaches
        and mechanisme of chunkint;
            -> the document structure based splitting.
            -> the recursive character text splitting.

        Args:
            max_chunk_size: the ceil of the max chunk size.
            seps: A list of seperators needed in the second mechanisme.
        """
        return super().chunks(max_chunk_size, seps)
