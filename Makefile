PYTHON := python3
SRC := src
MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
              --ignore-missing-imports --disallow-untyped-defs \
              --check-untyped-defs

install:
    uv sync

run:
    uv run $(PYTHON) -m $(SRC)

debug:
    uv run $(PYTHON) -m pdb $(SRC)
 
clean:
    rm -rf __pycache__ .mypy_cache .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

lint:
	flake8 $(SRC)
	mypy $(SRC) $(MYPY_FLAGS)
        
lint-strict:
	flake8 $(SRC)
	mypy $(SRC) --strict