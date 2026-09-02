import sys


class PythonChunker:
    def __init__(self, file_path: str) -> None:
        self.file_path: str = file_path

    def document_specific_splitter(
            self,
            max_chunk_size: int,       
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



    # for the recursive spliting we gonnna reuse the method in the markdown chunker



if __name__ == "__main__":
    try:
        file_path = sys.argv[1]
        max_chunk_size = int(sys.argv[2])

        
    except Exception as e:
        print(e)