TEX = main.tex
PDF = main.pdf

.PHONY: all clean distclean

all: $(PDF)

$(PDF): $(TEX) references.bib sn-jnl.cls sn-mathphys-num.bst
	latexmk -pdf -interaction=nonstopmode -halt-on-error $(TEX)

clean:
	latexmk -c

distclean:
	latexmk -C
