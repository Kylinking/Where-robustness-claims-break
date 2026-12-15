PY ?= python

.PHONY: reproduce tables figures check paper clean

reproduce: tables figures check

tables:
	$(PY) paper/analysis/make_tables.py
	$(PY) paper/analysis/make_ci.py

figures:
	$(PY) paper/analysis/make_figures.py
	$(PY) paper/analysis/make_fig3.py

check:
	$(PY) paper/analysis/check_refs.py

paper:
	cd paper && tectonic -X compile main.tex

clean:
	rm -f paper/main.aux paper/main.log paper/main.blg paper/main.bbl paper/main.out
