# PLOS ONE submission package

Target: **PLOS ONE**, Research Article. Decision date: 2026-12-15.

## Why PLOS ONE

- No page or figure limit; the paper is a 16-page evaluation with five figures and ten tables.
- PLOS ONE's criteria explicitly ask for technical soundness, appropriate controls and
  replication, and state that negative and zero results are considered. This paper closes off a
  ranking claim with a pre-specified protocol, four repeated architectures, paired bootstrap
  intervals and two environments, rather than proposing a new detector.
- PLOS ONE uses numbered Vancouver references and the supplied `plos2025.bst`; the manuscript
  already uses numeric citations.

## Files

- `manuscript.tex`, `manuscript.pdf`: single-file PLOS manuscript with line numbers. Figures are
  **captions only** in this PDF, as PLOS requires figures to be uploaded separately.
- `figures/Fig1.tif` ... `figures/Fig5.tif`: separate figure files. Order: Fig 1 variance, Fig 2
  condition curves, Fig 3 miss/false-alarm trajectories, Fig 4 cross-domain absolute losses,
  Fig 5 level-3 examples.
- `cover_letter.pdf` and `cover_letter.docx`.
- `refs.bib`, `plos2025.bst`.
- `preamble.tex` and `build.py`: rebuild the single-file manuscript from `paper/sections/` and
  `paper/tables/` after any text change.
- `make_figures.py`: rebuild the TIFFs from `paper/figures/*.pdf` (requires macOS `qlmanage` and
  Pillow).

## Rebuild

```bash
python plos_one/build.py
cd plos_one && tectonic -X compile manuscript.tex
```

From the repository root, the reading version is rebuilt with `make paper`; the submission
version is rebuilt separately because PLOS forbids embedded figures and `\input` in the
submission `.tex`.

## Submission-system fields

- Article type: Research Article.
- Title: Where robustness claims break: a two-domain, box-level evaluation of aquatic debris
  detectors under controlled image degradation (16 words).
- Short title: Where robustness claims break (28 characters).
- Author: Wentao Kang, Leshan Vocational and Technical College, Leshan, Sichuan, China.
- Corresponding author: Wentao Kang, kylinsmail@gmail.com.
- Abstract: the manuscript abstract is 256 words (limit 300); it contains no citations.
- Funding: no specific funding (confirm before submitting).
- Competing interests: none declared (confirm before submitting).
- Author contributions: sole author; CRediT statement is in the manuscript.
- Data availability: source datasets public (CC BY 4.0); derived artifacts and code at
  https://github.com/Kylinking/Where-robustness-claims-break.
- Code availability: same repository; `make reproduce` regenerates tables and Figures 1--5.
- Figures: five separate TIFFs; do not upload the manuscript PDF with figures embedded.
- Appendices A--D are kept in the manuscript; move them to Supporting Information if the editor
  requests it.

## Open items before pressing submit

- Confirm the affiliation, corresponding e-mail and whether an ORCID should be added.
- Confirm the funding and competing-interest statements.
- Confirm whether the target journal's AI-use policy requires a disclosure for writing or code
  assistance; add it in the submission system if so.
- Suggested/excluded reviewers are not prepared.
- Final read of the PDF preview and a last `make check` after any change.
