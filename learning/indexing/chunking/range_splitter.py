"""

Here we gonna figure out how we can splite ranges in side a list of ranges

"""

from typing import List, Tuple, Any

def check_range_size(ranges: list[Tuple[int, int]], max_size: int) -> None
    """
    This one its role just to check the range if they
    respects the max size if not we clear and we extend
    the new updated chunks list from teh range splitter
    """
    for range in ranges:
        size = range[1] - range[0]
        if size > max_size:
            ranges.clear()
            ranges.extend(range_splitter(ranges, range, size, max_size))

def range_splitter(
    ranges: list[Tuple[int, int]],
    range: Tuple[int, int],
    size: int,
    max_size: int
) -> List[Tuple[int, int]]:
    # ok the mechanism here is we splits by half
    new_ranges: List[Tuple[int, int]]= []

    while size <= max_size:
        half: float = size / 2
        # here where i have to found a mechanism of splitting now these ranges
        new_range: Tuple[int, int]= ()

    return []


if __name__ == "__main__":
    ranges = [(0, 7), (7, 15), (15, 27), (27, 30), (30, 42), (42, 45)]

    max_size = 10
    res = range_splitter(ranges, max_size)

    print(res)
