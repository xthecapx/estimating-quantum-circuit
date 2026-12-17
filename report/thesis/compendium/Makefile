LATEX = latexmk -pdf -interaction=nonstopmode -halt-on-error
QAQS = ../../../papers/h2-h3
QWARD_SOURCE ?= $(HOME)/Documents/docs/phd/papers/chilecon/paper_199.pdf
PROPOSAL = ../../../../thesis_proposal/context
DSR = ../../../../dsr-quantum-validation/paper

.PHONY: all outline thesis qaqs
all: outline thesis

outline:
	$(LATEX) outline.tex

thesis: articles/qward.pdf articles/teleportation.pdf articles/dsr.pdf qaqs
	$(LATEX) main.tex

qaqs:
	$(MAKE) -C $(QAQS)

# Seed only missing local copies. A replacement manuscript always takes precedence.
articles/qward.pdf:
	mkdir -p articles
	cp "$(QWARD_SOURCE)" $@

articles/teleportation.pdf:
	mkdir -p articles
	cp "$(PROPOSAL)/IEEE_Access_Quantum_Device_Benchmarking_2.pdf" $@

articles/dsr.pdf:
	mkdir -p articles
	cp "$(DSR)/sn-article.pdf" $@
