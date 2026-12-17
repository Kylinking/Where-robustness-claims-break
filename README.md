# Where robustness claims break

Code, data descriptors, evaluation outputs, manuscript source and the PLOS ONE submission package
for the paper *Where robustness claims break: a box-level evaluation of underwater debris detectors
under controlled image degradation*.

The reading version is [`paper/main.pdf`](paper/main.pdf) (LaTeX source in [`paper/`](paper/)). The
study evaluates six detectors on one underwater ROV benchmark derived from TrashCan, under five
controlled image-level degradations.

Target journal: PLOS ONE (Research Article). The submission files are in [`paper/plos_one/`](paper/plos_one/):
main-text manuscript, separate S1 Appendix, separate TIFF figures, cover letter, and declarations.

## Quick start: reproduce the tables and figures

The released CSV outputs in `runs/deg/` are sufficient to regenerate every numeric table and
Figures 1--3 without downloading images or retraining; Fig. 4 is generated from released
per-example predictions and source images:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make reproduce
```

`make reproduce` runs, in order:

- `make splits`: `make_splits.py` validates `data/groups.csv` and rebuilds the split lists;
- `make tables`: `paper/analysis/make_tables.py` and `paper/analysis/make_ci.py`;
- `make figures`: `paper/analysis/make_figures.py`, `make_fig3.py` and `make_fig4_examples.py`;
- `make check`: `make_splits.py --check` and `paper/analysis/check_refs.py`.

Fig. 4 is drawn from committed per-example predictions and four source images; it does not need
model weights. To rebuild the reading PDF (optional; needs Tectonic):

```bash
make paper
```

## Repository layout

```
paper/                 manuscript source, tables, figures, analysis scripts, compiled PDF
paper/plos_one/        PLOS ONE submission package (main text, S1 Appendix, TIFFs, cover letter, build scripts)
paper/CITATION_AUDIT.md  citation audit record (Crossref/DataCite/arXiv checks, fixes)
runs/deg/              released evaluation CSVs, per-image box counters, F1 outputs, split results
data/                  labels.zip, groups.csv, split lists, degradation manifests, source metadata
pilot_d2/              exploratory second-domain source-mapping and near-duplicate pilot; not part of the paper
run_configs/           per-run arguments (model, data, seed, epochs) for every checkpoint
resume_run.py          resume an interrupted training run from runs/baseline/<name>/weights/last.pt
rtdetr_second_seed.sh  train/evaluate RT-DETR-l seed 1; resumes from last.pt if interrupted
fse/                   FSE companion patch and toggle script
prepare_data.py        assemble merged datasets from downloaded source images
make_splits.py         validate groups.csv and rebuild the split lists
build_degraded.py      build the 15 degraded test sets for the underwater domain
train_baseline_merged.py   unified training recipe
deg_eval.py            clean and degraded test evaluation (mAP / mPC / RR inputs)
box_metrics.py         per-image TP/FP/FN counters at a fixed operating point
bootstrap_ci.py        image-level bootstrap intervals (single and paired)
f1_threshold.py        F1-optimal threshold analysis
eval_splits_test.py    test mAP for the four group-wise TrashCan splits
eval_merged.py         extra evaluation helper (mAP and image-level presence)
```

## Data

The raw images are not redistributed. The paper uses:

- **TrashCan** (underwater ROV domain): Hong, Fulton and Sattar (2020), arXiv:2007.08097; data DOI
  10.13020/g1gx-y834; we use the Roboflow `trashcan` v2 release (7,083 images, 2024-01-30, CC BY
  4.0), https://universe.roboflow.com/trashcan/trashcan-5aie2/dataset/2.

The released labels (`data/labels.zip`), group manifest (`data/groups.csv`), split lists
(`data/splits/`) and degradation manifests (`data/manifests/`) are derived from this source. The
TrashCan labels keep only debris categories, merge them into one class, and discard frames without
a debris box (5,045 images).

Splits are made by video group. The benchmark has 264 video groups (filename prefix `vid_XXXXXX`);
no group crosses a split. `data/groups.csv` records the group and split of every image;
`make_splits.py --check` validates the mapping, and `make_splits.py` rebuilds all split lists.

A second, turbid-surface dataset (Turbid-floater, Zhong et al., *Scientific Reports* 16:1373,
2025) was examined but is **not used in the paper**. Its public release provides no source-video
identifiers, and the available filename-prefix split allowed near-duplicate frames to cross
train/validation/test. Exploratory D2 data, result CSVs, tables/figures and scripts are retained in
the repository (`runs/deg/turbid_*`, `pilot_d2/`, `paper/analysis/make_r.py`); they are not part of
the manuscript. See `pilot_d2/SUMMARY.md`.

Rebuild the merged dataset from downloaded images:

```bash
python prepare_data.py --trashcan-raw /path/to/trashcan-export \
  --turbid-raw /path/to/Turbid-floater
python build_degraded.py trashcan
```

`prepare_data.py` links images into `datasets/merged/{trashcan,turbid}` and builds the three
alternative TrashCan splits under `datasets/var/`. Use `--copy` to copy images instead of
symlinking them. `build_degraded.py` writes the 15 degraded test sets plus YAML files and a
manifest. The exact implementation parameters are in `build_degraded.py`, the manifests, and the
paper's operator table.

## Training and evaluation

All runs use the same recipe except batch size and epoch budget: 640 px input; YOLO runs use batch
16 and 150 epochs; RT-DETR-l uses batch 8 and 100 epochs; no early stopping; COCO-pretrained
weights; one Apple M-series GPU (scripts currently set `device="mps"`; change it for CUDA or CPU);
and fixed seeds. Example runs:

```bash
python train_baseline_merged.py --data datasets/merged/trashcan.yaml --model yolov8n.pt --name y8n_s0 --seed 0
python train_baseline_merged.py --data datasets/merged/trashcan.yaml --model rtdetr-l.pt --name rtdetr_l_s0 --seed 0 --epochs 100 --batch 8
python train_baseline_merged.py --data datasets/merged/trashcan.yaml --model rtdetr-l.pt --name rtdetr_l_s1 --seed 1 --epochs 100 --batch 8
```

To resume an interrupted run, use `python resume_run.py runs/baseline/<name>`; the RT-DETR-l
seed-1 chain is wrapped by `rtdetr_second_seed.sh`.

The exact model, data, seed and epoch settings for every reported checkpoint are in
`run_configs/`. Alternative split runs use `datasets/var/trashcan_s{1,2,3}/trashcan_s*.yaml`.

The FSE companion variant needs a small patch to Ultralytics 8.4.215; see [`fse/README.md`](fse/README.md).
It is reported as a negative result in the paper.

Evaluation helpers:

- `deg_eval.py`: clean and degraded test mAP; writes one CSV row per checkpoint and condition.
- `box_metrics.py`: per-image TP/FP/FN counts at confidence 0.25 and IoU 0.5.
- `bootstrap_ci.py`: 95% image-bootstrap intervals, including paired differences.
- `f1_threshold.py`: F1-optimal clean-test confidence threshold per checkpoint.
- `eval_splits_test.py`: test mAP for the four group-wise TrashCan splits.

The released `runs/deg/` CSVs are the source of the paper's tables and figures. They are retained
so that the numbers can be checked without retraining. Hardware and package versions can change
retrained results slightly; the released files are the exact outputs used in the manuscript.

## PLOS ONE submission package

`paper/plos_one/` contains the template-based submission:

- `manuscript.tex` / `manuscript.pdf`: PLOS main text with line numbers and no appendix; figures
  are captions only, as PLOS requires separate figure files.
- `S1_Appendix.tex` / `S1_Appendix.pdf`: appendices A--D as Supporting Information; their
  caption is in the main text.
- `figures/Fig1.tif` ... `figures/Fig4.tif`: four separate 300 dpi TIFFs.
- `cover_letter.pdf`, `cover_letter.docx`.
- `refs.bib`, `plos2025.bst`, `preamble.tex`, `build.py`, `make_figures.py`, `README.md`.
- Author: Wentao Kang, Leshan Vocational and Technical College, Leshan, Sichuan, China;
  corresponding e-mail kangwentao@lszyxy.edu.cn.

Rebuild the submission manuscript from the current sections and tables:

```bash
make plos
```

This runs `paper/plos_one/build.py` (flattening sections and tables, stripping embedded figures,
splitting the appendix into S1) and compiles `manuscript.tex` and `S1_Appendix.tex` with
Tectonic. See `paper/plos_one/README.md` for the submission fields; author information, ORCID,
funding/competing statements, the AI-use disclosure and the decision not to provide reviewers are
recorded in the manuscript and submission notes.

## Scope and caveats

- The paper is a single-domain evaluation of one underwater ROV benchmark. The second turbid-surface
  dataset is excluded because its public release does not support a source-group split; its
  exploratory artifacts are retained but not claimed.
- `runs/deg/box_metrics_summary.md` and `runs/deg/two_domain_summary.md` are not included: they are
  internal working notes and are stale in places. The authoritative tables are in `paper/tables/`,
  generated from `runs/deg/` by the scripts.
- The FSE patch is the final A2C2f frequency-spatial gate used for this release; the earlier
  `yolo12n-fse*.yaml` variants from the exploration are not included.
- Citation metadata, the TrashCan author correction, the Redmon citation, the AquaTax-4 attribution
  fix and the He et al. 2026 addition are recorded in `paper/CITATION_AUDIT.md`.
- He et al. (2026, `Sustainability` 18(17):8986) is cited as a three-seed, group-disjoint underwater
  method study, and Xie et al. (2026, `Journal of Hydroinformatics` 28(9):1198--1218) as a
  floating-garbage robustness study; both are distinguished in Related work and Table 1.
- A search snippet suggests Xie et al. also ran a dataset-repartition experiment; the full text was
  not accessible, so that detail is not used in the paper.

## License

Code in this repository is released under the Apache License 2.0 (`LICENSE`). The source datasets
and the derived labels/splits remain subject to the CC BY 4.0 licenses of TrashCan and
Turbid-floater; cite the original sources when using them. The FSE patch applies to Ultralytics
8.4.215, which is distributed under its own license.