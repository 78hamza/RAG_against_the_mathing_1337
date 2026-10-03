PYTHON := python3
SRC := src

MYPY_FLAGS := \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs


.PHONY: install run debug clean lint lint-strict


install:
	uv sync


run:
	uv run $(PYTHON) -m $(SRC)


debug:
	uv run $(PYTHON) -m pdb -m $(SRC)


clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete


lint:
	uv run flake8 $(SRC)
	uv run mypy $(SRC) $(MYPY_FLAGS)


lint-strict:
	uv run flake8 $(SRC)
	uv run mypy $(SRC) --strict