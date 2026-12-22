# One command rebuilds and checks everything: make check
PY ?= python3

check:
	$(PY) -m cos check . --tests

example:
	$(PY) examples/walkthrough.py

.PHONY: check example
