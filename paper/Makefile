PY ?= python
ROOT := ..

.PHONY: all tables figures pdf clean check

all: tables figures pdf

tables:
	$(PY) analysis/make_tables.py
	$(PY) analysis/make_ci.py
	$(PY) analysis/make_r.py

figures:
	$(PY) analysis/make_figures.py
	$(PY) analysis/make_fig3.py
	$(PY) analysis/make_fig5.py

pdf: tables
	tectonic -X compile main.tex

check: tables
	$(PY) analysis/check_refs.py

clean:
	rm -f main.pdf main.aux main.log main.bbl main.blg main.out
	rm -rf tables/*.tex

.DEFAULT_GOAL := all
