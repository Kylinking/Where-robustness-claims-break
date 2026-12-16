#!/bin/bash
# Second training seed for RT-DETR-l (seed 1) plus the same evaluation
# chain used for seed 0: clean/degraded mAP matrix and box-level counters.
# Idempotent and resumable: finishes from last.pt if training was interrupted,
# skips completed work, and skips outputs that already exist.
# Start with:
#   nohup caffeinate -dimsu ./rtdetr_second_seed.sh >/dev/null 2>&1 &
set -u
cd "$(dirname "$0")" || exit 1

PY=/opt/miniconda3/envs/yolo/bin/python
NAME=rtdetr_l_s1
LOG=runs/baseline/rtdetr_second_seed.log
export PYTHONUNBUFFERED=1
mkdir -p runs/baseline runs/deg/boxes
exec >> "$LOG" 2>&1

echo "=== rtdetr second seed start $(date)"

# Do not overlap with another baseline training run.
while pgrep -f "train_baseline_merged.py" >/dev/null; do
    sleep 60
done

DONE=0
if [ -f "runs/baseline/$NAME/results.csv" ]; then
    DONE=$(( $(wc -l < "runs/baseline/$NAME/results.csv") - 1 ))
fi

if [ -f "runs/baseline/$NAME/weights/best.pt" ] && [ "$DONE" -ge 100 ]; then
    echo "$NAME: training complete ($DONE epochs), skip"
elif [ -f "runs/baseline/$NAME/weights/last.pt" ]; then
    echo "$NAME: resume from epoch $DONE $(date)"
    $PY -u resume_run.py "runs/baseline/$NAME" >> "runs/baseline/$NAME.log" 2>&1
    echo "$NAME: resume end $(date)"
else
    echo "$NAME: training start $(date)"
    $PY -u train_baseline_merged.py --data datasets/merged/trashcan.yaml \
        --name "$NAME" --seed 1 --model rtdetr-l.pt --epochs 100 --batch 8 \
        > "runs/baseline/$NAME.log" 2>&1
    echo "$NAME: training end $(date)"
fi

if [ ! -f "runs/baseline/$NAME/weights/best.pt" ]; then
    echo "$NAME: NO CHECKPOINT, aborting"
    exit 1
fi

DONE=0
if [ -f "runs/baseline/$NAME/results.csv" ]; then
    DONE=$(( $(wc -l < "runs/baseline/$NAME/results.csv") - 1 ))
fi
if [ "$DONE" -lt 100 ]; then
    echo "$NAME: training incomplete ($DONE epochs), aborting before evaluation"
    exit 1
fi

if [ -f "runs/deg/matrix_${NAME}.csv" ]; then
    echo "$NAME: degradation matrix exists, skip"
else
    $PY -u deg_eval.py --models "runs/baseline/$NAME" --out "runs/deg/matrix_${NAME}.csv"
    echo "$NAME: degradation matrix done $(date)"
fi

if [ -f "runs/deg/boxes/${NAME}__clean.csv" ]; then
    echo "$NAME: box metrics exist, skip"
else
    $PY -u box_metrics.py --model "runs/baseline/$NAME" \
        --data datasets/merged/trashcan.yaml --split test \
        --out "runs/deg/boxes/${NAME}__clean.csv"
    for c in reflection_l3 dark_l3 rain_l3 turbid_l3 small_l3; do
        $PY -u box_metrics.py --model "runs/baseline/$NAME" \
            --data "datasets/deg/$c.yaml" --split val \
            --out "runs/deg/boxes/${NAME}__$c.csv"
    done
    echo "$NAME: box metrics done $(date)"
fi

echo "=== rtdetr second seed complete $(date)"
