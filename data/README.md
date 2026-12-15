# Data and result artifacts

This directory contains the derived artifacts needed to rebuild the merged datasets and the degradation sets.
The source images are **not redistributed** here; download them from the original releases.

## Sources

| Domain | Source | Release | License |
|---|---|---|---|
| Domain 1 (underwater ROV) | TrashCan, Hong, Fulton and Sattar (2020), arXiv:2007.08097 | Roboflow `trashcan` v2, 7,083 images (2024-01-30); working set 5,045 images | CC BY 4.0 |
| Domain 2 (turbid surface) | Turbid-floater, Zhong et al. (2025), Scientific Reports 16:1373 | Zenodo 10.5281/zenodo.15631053; 2,998 images | CC BY 4.0 |

Links: https://arxiv.org/abs/2007.08097, https://doi.org/10.13020/g1gx-y834, https://universe.roboflow.com/trashcan/trashcan-5aie2/dataset/2, https://doi.org/10.1038/s41598-025-31043-9, https://doi.org/10.5281/zenodo.15631053.

## What is released

- `labels.zip`: cleaned labels. TrashCan keeps only the `trash_*` categories, merges them into one class, and drops frames left without a debris box (5,045 images). Turbid-floater labels are used as released (2,998 images). Unzip with `prepare_data.py`.
- `groups.csv`: one row per image with `domain`, `image`, `group_id`, and the main and alternative split assignments. Domain 1 has 264 video groups (prefix `vid_XXXXXX`); Domain 2 has 2,029 filename-prefix groups (prefix before `.rf.`, 1 to 5 images each); 2,293 groups in total. No group crosses a split.
- `make_splits.py` at the repository root validates `groups.csv` and rebuilds all 15 split lists; `--check` only validates.
- `splits/trashcan_*.txt` and `splits/turbid_*.txt`: main split lists (image file names), derived from the group assignments.
- `splits/trashcan_s1_*.txt`, `splits/trashcan_s2_*.txt`, `splits/trashcan_s3_*.txt`: three alternative group-wise TrashCan splits used for the split-variance estimate.
- `manifests/deg_manifest.json` and `manifests/deg_turbid_manifest.json`: generation parameters and condition tags for the 15 degraded test sets per domain.
- `source_metadata/`: the Roboflow export README and license metadata.

## Building the datasets

1. Download the two source image sets. The TrashCan Roboflow export should contain `train/images`, `valid/images` and `test/images`; the Turbid-floater download should contain `images/train` and `images/val`.
2. From the repository root:

```bash
python prepare_data.py \
  --trashcan-raw /path/to/trashcan-export \
  --turbid-raw /path/to/Turbid-floater
```

This unzips the released labels into `datasets/merged/*/labels/`, links (or with `--copy`, copies) the images into `datasets/merged/*/images/{train,val,test}/`, and builds the three alternative splits under `datasets/var/trashcan_s{1,2,3}/`.

3. Generate the degraded test sets:

```bash
python build_degraded.py trashcan
python build_degraded.py turbid
```

`build_degraded.py` reads `datasets/merged/<domain>/images/test` and writes `datasets/deg/` (TrashCan) or `datasets/deg_turbid/` (Turbid-floater), together with YAML files and a fresh manifest.

## Result CSVs

`runs/deg/` contains the released evaluation outputs used by the paper:

- `matrix_*.csv`: clean and 15-condition test mAP50/mAP50-95/precision/recall per checkpoint.
- `turbid_bench_*.csv`: Domain 2 evaluation outputs.
- `boxes/*.csv`: per-image TP/FP/FN counters at confidence 0.25 and IoU 0.5 for the box-level tables and bootstrap intervals.
- `boxes_f1/*.csv` and `f1_threshold.csv`: clean-test F1-optimal threshold outputs.
- `splits_test.csv`: test mAP50 for the four group-wise TrashCan splits.
- `pearson_checkpoints.csv` and `pearson_summary.csv`: the 16 checkpoints and the clean-mAP50/RR correlations (`make_r.py`).

`make reproduce` regenerates the numeric tables and Figures 1--4 from the released CSVs, regenerates Fig. 5 from its per-example predictions and source images, and recomputes the correlations and split checks.

## Attribution

If you use these artifacts, cite the two source datasets and the paper. The labels and split lists are derived from CC BY 4.0 sources and are provided under the same attribution terms; the images remain subject to their original licenses.
