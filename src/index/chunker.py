from abc import ABC, abstractmethod


class Chunker(ABC):
    """Abstract Base Class for the Chunker."""
    def __init__(self, file_path: str) -> None:
        self.file_path: str = file_path
        self.raw_data: str = self.load_raw_data
        self.data: list[str] = (
            self.raw_data.splitlines(keepends=True)
        )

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
        except (PermissionError, FileNotFoundError, ValueError):
            return ""

    @abstractmethod
    def is_boundary(self, line: str) -> bool:
        """Checks if the current line is a boundary."""
        pass

    @abstractmethod
    def document_structure_based_splitter(self) -> list[tuple[int, int]]:
        """
        The document-structure based splitter mechanisme,
        returns a list of chunks with (start, end).

        Return:
            A list of chunks that may exceed the max_chunk_size
            and here where we go to the recursive splitter.
        """
        pass
    
    @abstractmethod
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
        candidate: list[int] = [span[0]]

        start, end = span[0], span[1]
        while True:
            i = text.find(sep, start, end)
            if i == -1:
                break
            else:
                start = i + len(sep)
                candidate.append(start)
        candidate.append(end)
        return candidate

    @abstractmethod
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
            - chunk_ranges: A list of (start, end) ranges.
            - max_chunk_size: the max chunk size of a single chunk.
            - seps: A list of seperators.
    
        Return:
            A new updated list of chunk ranges
            respects the max_chunk_range.
        """
        pass

    @abstractmethod
    def split_by_fixed_size(
        self,
        span: tuple[int, int],
        max_chunk_size: int
    ) -> list[tuple[int, int]]:
        """
        The fall back function if the separators list is empty
        we fall back to fixed cutting size.

        Args:
            - span: the tuple of (start, end).
            - max_chunk_size: the max chunk size.

        Returns:
            A list of spans.
        """
        pass

    @abstractmethod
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
            - span: the tuple of (start, end).
            - text: the raw text data.
            - max_chunk_size: the max chunk size.
            - seps: the list of separators.
        """
        pass

    @abstractmethod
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
            - max_chunk_size: the ceil of the max chunk size.
            - seps: A list of seperators needed in the second mechanisme.
        """
        final_chunks: list[tuple[int, int]] = []

        text = self.load_raw_data
        document_based_chunks = self.document_structure_based_splitter()
        if not document_based_chunks:
            return []

        for span in document_based_chunks:
            size = span[1] - span[0]
            if size <= max_chunk_size:
                final_chunks.append(span)
            else:
                final_chunks.extend(self.recursive_splits(
                    span,
                    text,
                    max_chunk_size,
                    seps
                ))

        return final_chunks