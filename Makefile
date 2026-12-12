# uqbar development commands. See README.md.
#
#   make setup   create .venv and make the libraries in src/ importable from it
#   make test    run every test in tests/
#   make clean   remove .venv and Python caches
#
# To use a particular interpreter:  make setup PYTHON=/path/to/python3

PYTHON ?= python3
VENV := .venv
PY := $(VENV)/bin/python

.PHONY: setup test clean

# Offline and standard library only: a virtual environment, plus one .pth file
# in it that puts src/ on the import path (what an "editable install" does).
setup:
	@$(PYTHON) -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else "uqbar needs Python 3.9 or newer; this is " + sys.version.split()[0])'
	$(PYTHON) -m venv --clear $(VENV)
	@$(PY) -c 'import pathlib, sysconfig; pathlib.Path(sysconfig.get_path("purelib"), "uqbar.pth").write_text(str(pathlib.Path("src").resolve()) + "\n", encoding="utf-8")'
	@$(PY) -c 'import sys; print("Set up", sys.prefix, "with Python", sys.version.split()[0])'
	@echo "Next: make test"

test:
	@test -x $(PY) || { echo "No $(VENV) here yet. Run 'make setup' first."; exit 1; }
	$(PY) -m unittest discover -s tests

clean:
	rm -rf $(VENV)
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
