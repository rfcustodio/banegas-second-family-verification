# `paper/`: the paper

| File | Content |
|---|---|
| `main.tex` | LaTeX source in the IEEE Access template (a copy of the Overleaf master). |
| `supplement.tex`, `supplement.pdf` | Supplementary Material: proofs of Theorem 13, Corollary 16, Propositions 17 and 20 and Lemma 19; Tables S1 and S2; Figures S1 and S2. It cites theorem and equation numbers of `main.pdf` literally, so update it if the numbering of the main text moves. |
| `refs.bib` | Bibliography (BibTeX), shared by `main.tex` and `supplement.tex`. |
| `IEEEtran.bst` | BibTeX style used by both documents. |
| `main.pdf` | Compiled paper (20 pages). |
| `ieeeaccess.cls`, `IEEEtran.cls`, `logo.png`, `notaglinelogo.png`, `bullet.png` | IEEE Access template files (do not edit). |
| `fig_strips.pdf` | Figure S1 of the Supplementary Material (strip decomposition for $f_{6,3}$); made by `make_fig_strips.py`. |
| `fig_comb.pdf`, `fig_comb.tex` | Figure S2 of the Supplementary Material (comb sums) and its TikZ source (`pdflatex fig_comb`). |
| `fig_gain.pdf` | Figure 1: greedy count minus closed form; made by `generator/make_figures.py` from `data/paar150.txt`. |
| `fig_census.pdf` | Figure 2: cost per bit by degree, with both constructions; made by `generator/make_figures.py` from `data/census_alg2.json`. |
| `*.jpg` | Author photographs for the biographies. |

**Compile** (any TeX Live or MacTeX):

```bash
cd paper
pdflatex main && bibtex main && pdflatex main && pdflatex main
pdflatex supplement && bibtex supplement && pdflatex supplement && pdflatex supplement
```

or `make paper` from the repository root.

**Numbering.** Theorems, propositions, lemmas, corollaries, definitions, examples and
observations share one counter. `docs/CLAIMS.md` uses the numbers of the compiled PDF:
Def. 1, Prop. 2, Def. 3, Prop. 4, Lemma 5, Def. 6, Thm. 7, Thm. 8, Prop. 9, Cor. 10,
Ex. 11, Lemma 12, Thm. 13, Ex. 14, Prop. 15, Cor. 16, Prop. 17, Obs. 18, Lemma 19, Prop. 20.
Sections are numbered I to X. If the text changes and the numbering moves, update
`CLAIMS.md` and the labels printed by the scripts.
