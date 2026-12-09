# IJHS manuscript

Target: *Indian Journal of History of Science* (Springer / INSA). Springer Nature LaTeX template v3.1,
option `sn-chicago` (author-date, as IJHS requires).

Build (TeX Live / MiKTeX, or upload this folder to Overleaf):

    pdflatex main
    bibtex main
    pdflatex main
    pdflatex main

Add `referee` to the class options for a double-spaced review copy.

Before submission:
- replace the author/affiliation placeholders and complete Acknowledgements, Funding, Author contribution;
- add the repository / Zenodo DOI under Data and Code availability;
- resolve every `% VERIFY` comment in references.bib;
- submit via https://www.editorialmanager.com/ijhs/
