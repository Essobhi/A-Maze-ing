VENV = env
PYTHON = python3
PIP = $(VENV)/bin/pip
CONFIG = config.txt


install:
	python -m venv $(VENV)
	$(PIP) install -e .
	$(PIP) install flake8 mypy

run:
	@$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	rm -rf __pycache__ mazegen/__pycache__ .mypy_cache $(VENV) maze.txt

lint:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
