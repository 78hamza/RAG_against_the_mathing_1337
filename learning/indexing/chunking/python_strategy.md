# alright here where i will setup what is the strategy to follow for python chunking 

## Claude strategy inspiration

```claude
Pass 1 — structural

Boundaries: top-level class, top-level def, and methods inside classes. Not if/for/while — those live inside bodies.
A boundary line starts (after its indent) with def , async def , or class .
Block end: the block runs until the next non-blank line whose indent is ≤ the boundary line's indent. Blank lines belong to the block that precedes them.
Decorators attach to the definition below them. When you find a def/class, walk backwards over any immediately preceding @ lines and start the chunk there.
Module-level code (imports, constants, logger = ...) before the first definition becomes its own chunk. Your ground truth confirms it's a valid target.
Fence-equivalent: track triple-quoted strings so a docstring containing def or column-0 text doesn't register as a boundary. Same shape as your Markdown fence tracker.

Pass 2 — oversized

Reuse your existing recursive_splitter. Separators for code: ["\n\n", "\n", " "]. Blank lines are weaker signal in code than in prose, but they're still the coarsest thing available.

Pass 3 — breadcrumbs

Each method chunk's text gets ClassName.method_name prepended. Questions quote identifiers verbatim, and class names are identifiers — a method chunk that doesn't contain its class name can't match a question that names it.

Implementation choice

Indentation scan, not ast. Three reasons: ast gives line numbers you'd have to convert to offsets, it raises on any file that doesn't parse, and your Markdown scanner already established the line-walk-with-position pattern — this is the same loop with a different is_boundary test.

What you're reusing

The position-tracking loop, the pos > section_start guard, the final-section append, the fence-state pattern, the whole splitter. Only is_boundary and the block-end rule are new.
```


## My inspired strategy

alright we have to set some of rules for the chunking and they are defined as boundaries:

- top level class, top level def and methods inside the classes
- a boundary line starts (after its indent) with def, async def or class.
- so the stop or hte end is next indent <= previous cutted indent blank lines belong to hte the block taht proceed them.
- decorators are attached to hte definition below then when we find a def/class we go one step backword and any line start with @ we start the chunk there.
- module level code (imports, logger, constants...) before teh first definition they are isolated chunks.
