# PLOS ONE submission package

Target: **PLOS ONE**, Research Article. Decision date: 2026-12-15.

## Why PLOS ONE

- No page or figure limit; the paper is a 13-page main text plus a 2-page S1 Appendix, with five
  figures and seven main tables.
- PLOS ONE's criteria explicitly ask for technical soundness, appropriate controls and
  replication, and state that negative and zero results are considered. This paper closes off a
  ranking claim with a pre-specified protocol, five replicated architectures, paired bootstrap
  intervals and two environments, rather than proposing a new detector.
- PLOS ONE uses numbered Vancouver references and the supplied `plos2025.bst`; the manuscript
  already uses numeric citations.

## Files

- `manuscript.tex`, `manuscript.pdf`: single-file PLOS main text with line numbers. Figures are
  **captions only** in this PDF, as PLOS requires figures to be uploaded separately. The main
  file contains no appendix; the Supporting Information caption points to S1 Appendix.
- `S1_Appendix.tex`, `S1_Appendix.pdf`: the four appendices (full matrix, reproducibility,
  threshold sensitivity, paired CIs) as Supporting Information, with their tables and citations.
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
cd plos_one && tectonic -X compile S1_Appendix.tex
```

The reading version is rebuilt with `make paper`; the submission version is rebuilt separately
because PLOS forbids embedded figures and `\input` in the submission `.tex`.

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
- Code availability: same repository; `make reproduce` regenerates tables and Figures 1--4,
  Fig. 5, the r summary and the split checks.
- Figures: five separate TIFFs; do not upload the manuscript PDF with figures embedded.
- Appendices A--D are uploaded as `S1_Appendix.pdf`; `manuscript.pdf` contains only the
  Supporting Information caption, not the appendix body.

## Open items before pressing submit

- Confirm the affiliation, corresponding e-mail and whether an ORCID should be added.
- Confirm the funding and competing-interest statements.
- Confirm whether the target journal's AI-use policy requires a disclosure for writing or code
  assistance; add it in the submission system if so.
- Suggested/excluded reviewers are not prepared.
- The PLOS build still prints a `lineno.sty` UTF-8 warning under Tectonic; line numbers render and
  there is no overfull. Record it as a known build warning unless the production system switches
  engine.
- Final read of the PDF preview and a last `make check` after any change.
