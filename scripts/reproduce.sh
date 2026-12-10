#!/usr/bin/env bash
# Reproduce rezultatele din raport (pe setul dev): predictie + evaluare.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
python3 scripts/predict data/raw/dev_fragments.csv results/dev_pred.csv
PYTHONPATH=src python3 -m snomed_ro.evaluate results/dev_pred.csv data/raw/dev_labels.csv --json results/dev_metrics.json
echo "Metrici salvate in results/dev_metrics.json"
