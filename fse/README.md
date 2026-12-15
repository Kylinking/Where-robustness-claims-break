# Frequency-spatial enhancement (FSE) companion variant

The six-detector panel includes one companion variant: YOLOv12n with a frequency-spatial enhancement (FSE) gate in the A2C2f feature-pyramid blocks (`YOLOv12n+FSE`). It was trained by patching the installed Ultralytics 8.4.215 `block.py`; the patch is provided here for reproducibility.

## Apply the patch

```bash
python -c 'import ultralytics, pathlib; print(pathlib.Path(ultralytics.__file__).parent.parent)'
# run the printed path as SITE below
SITE=$(python -c 'import ultralytics, pathlib; print(pathlib.Path(ultralytics.__file__).parent.parent)')
patch -p1 -d "$SITE" < fse/ultralytics_block.patch
```

The patch adds `FreqSpatialGate` and the HWD block used by the frequency-spatial variant. It is tested against `ultralytics==8.4.215`.

## Toggle the gate

Vanilla YOLOv12n runs use the same base architecture with the gate disabled:

```bash
python fse/patch_vanilla.py off   # vanilla YOLOv12n
python fse/patch_vanilla.py on    # restore the FSE gate
```

After the patch is applied, the FSE runs (`tc_s0`, `tc_s0_seed1`, `tc_s0_seed2`) use the gate on; the vanilla YOLOv12n runs (`y12n_vanilla*`) use it off. The training script is `train_baseline_merged.py`; use `--model yolo12n.pt` and the seeds in `run_configs/`.

## Scope note

The FSE result is reported as a negative result in the paper. Its evaluation outputs are included in `runs/deg/`; `make reproduce` uses those outputs and does not require running this patch.