from src.index.chunker.chunker_base import Chunker


class MarkdownChunker(Chunker):
    def __init__(self, file_path: str) -> None:
        super().__init__(file_path)

    def is_boundary(self, line: str) -> bool:
        """Helper method to check if the header"""
        if '#' not in line:
            return False
        dashes_len = len(line) - len(line.lstrip('#'))
        return not dashes_len > 3

    def check_fense(self, line: str) -> bool:
        """Helper to check if we are in fense."""
        return "```\n" in line or "```" in line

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
        seps: list[str],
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

    # This is the fall-back ajami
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
        return super().recursive_splits(
            span, text, max_chunk_size, seps
        )

    def document_structure_based_splitter(self) -> list[tuple[int, int]]:
        """
        The document-structure based splitter mechanisme,
        returns a list of chunks with (start, end).

        Return:
            A list of chunks that may exceed the max_chunk_size
            and here where we go to the recursive splitter.
        """
        chunks: list[tuple[int, int]] = []

        start_section = 0
        pos = 0
        is_fense = False
        for line in self.data:
            if self.check_fense(line):
                is_fense = not is_fense
            if (
                self.is_boundary(line)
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
