# algorithm for markdown document chunkgin

## the final product

what we need a is a list of tuple chunks (start, end) that define each chunk start and end offsits, 
and to do we need to follow these steps, but before let's know what we have to take consideration from:
- code section for better not be cutted, so the comments are not cutted as a chunk
- chunks must not extend the max_chunk_size
- chunks with small size we merges it

so now for the algorithm:

just to be know the headers for now we choose working with `#` and `##`

now in the scanning operation we walk through lines we use splitlines method with keepends True, and we need these three variables:
    - pos: track the offset
    - start_section: define the start position of a header
    - chunks: the vault of the chunk tuples
    - fense: to check if i am in the code blocks or not
now the alrorith is with each line we check if it is a header if yes
we check if the pos > start_section or not and if the is_fense is False if True then we emit the chunk
but if the line is fense then we flip the is_fense = not is_fense the case where we found the header and we chck the fense and it is True
here we 