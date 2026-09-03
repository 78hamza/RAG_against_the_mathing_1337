from abc import ABC, abstractmethod


class Chunker(ABC):
    """Abstract Base Class for the Chunker."""
    def __init__(self, file_path: str) -> None:
        self.file_path: str = file_path
        self.data: list[str] = (
            self.raw_data.splitlines(keepends=True)
        )
        self.raw_data: str = self.load_raw_data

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
        pass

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
