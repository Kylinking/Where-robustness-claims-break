# PLOS ONE submission package

Target: **PLOS ONE**, Research Article. Decision date: 2026-12-15.

## Why PLOS ONE

- No page or figure limit; the paper is a 12-page main text plus a 2-page S1 Appendix, with four
  figures and eight tables (five main, three in S1).
- PLOS ONE's criteria explicitly ask for technical soundness, appropriate controls and
  replication, and state that negative and zero results are considered. This paper closes off a
  ranking claim with a pre-specified protocol, six replicated architectures and paired bootstrap
  intervals on one underwater benchmark, rather than proposing a new detector.
- PLOS ONE uses numbered Vancouver references and the supplied `plos2025.bst`; the manuscript
  already uses numeric citations.

## Cross-references

The main text has no appendix. S1 tables are numbered 1--3 (full matrix, threshold table, paired CIs); main-text references to them render as S1 Table 2 and S1 Table 3. `build.py` rewrites `tab:f1` and `tab:ci` accordingly and fails on unresolved labels.

## Files

- `manuscript.tex`, `manuscript.pdf`: single-file PLOS main text with line numbers. Figures are
  **captions only** in this PDF, as PLOS requires figures to be uploaded separately. The main
  file contains no appendix; the Supporting Information caption points to S1 Appendix.
- `S1_Appendix.tex`, `S1_Appendix.pdf`: the two appendices (full matrix; reproducibility, including
  threshold sensitivity and paired CIs) as Supporting Information, with their tables and citations.
- `figures/Fig1.tif` ... `figures/Fig4.tif`: separate figure files. Order: Fig 1 condition curves,
  Fig 2 miss/false-alarm trajectories, Fig 3 variance, Fig 4 level-3 examples.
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
- Title: Where robustness claims break: a box-level evaluation of underwater debris detectors
  under controlled image degradation (15 words).
- Short title: Where robustness claims break (28 characters).
- Author: Wentao Kang, Leshan Vocational and Technical College, Leshan, Sichuan, China.
- Corresponding author: Wentao Kang, kylinsmail@gmail.com.
- Abstract: the manuscript abstract is 231 words (limit 300); it contains no citations.
- Funding: no specific funding (confirm before submitting).
- Competing interests: none declared (confirm before submitting).
- Author contributions: sole author; CRediT statement is in the manuscript.
- Data availability: TrashCan public (CC BY 4.0); derived artifacts and code at
  https://github.com/Kylinking/Where-robustness-claims-break. Exploratory D2 artifacts are retained
  but not used in the paper.
- Code availability: same repository; `make reproduce` regenerates tables and Figures 1--3, Fig. 4
  from its released predictions and source images, and the split checks.
- Figures: four separate TIFFs; do not upload the manuscript PDF with figures embedded.
- Appendices A--B are uploaded as `S1_Appendix.pdf`; `manuscript.pdf` contains only the
  Supporting Information caption, not the appendix body.

## Open items before pressing submit

- Confirm the affiliation and corresponding e-mail; the corresponding author needs an ORCID iD
  (register at https://orcid.org and verify it in the submission system). Add the iD to the title page.
- Confirm the funding and competing-interest statements; replace the current no-funding / no-competing
  wording only if there is a grant or a conflict to declare.
- PLOS requires a dedicated AI-use statement at the end of Methods, naming the tool and version and
  describing what it was used for. The current draft has none; fill `paper/AUTHOR_INFO_FILL_IN.md`.
- Suggested/excluded reviewers (3--5 names with affiliations and e-mails) are not prepared.
- Update the cover-letter date from 15 December 2026 to the submission date.
- The PLOS build still prints a `lineno.sty` UTF-8 warning under Tectonic; line numbers render and
  there is no overfull. Record it as a known build warning unless the production system switches
  engine.
- Final read of the PDF preview and a last `make check` after any change.