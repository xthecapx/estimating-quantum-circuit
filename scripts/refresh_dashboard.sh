#!/usr/bin/env bash
# Refresh the dashboard after experiments/dataset_out gained new jobs.
# Offline: no QPU jobs, no network, no IBM credentials.
#
#   bash scripts/refresh_dashboard.sh --ionq [--e2e]
#   bash scripts/refresh_dashboard.sh [--export] [--skip-ml] [--e2e] [--previous REV]
#
#   --ionq           build from existing exports and frozen IonQ predictions only
#   --export         first re-export experiments/dataset_out from the local records
#   --skip-ml        skip model retraining (restamp, cost, comparison, playground, build only)
#   --e2e            also run the Playwright browser tests
#   --previous REV   git revision holding the previous export (default: see below)
#
# What it does, in order:
#   1. Re-stamp the snapshots that must NOT change when rows are only added:
#        estimation  chip models used on the Findings tab
#        decay       built from training rows only
#        prospective frozen, pre-registered validation scores
#      The re-stamp first verifies that every existing row and column is byte-identical
#      in the new export and refuses otherwise.
#   2. Retrain the multi-provider QAQS models and rewrite the training and validation
#      snapshots (ml_estimation --include-braket). The frozen models in
#      report/ml_estimation/models are never touched.
#   3. Refit the execution-cost model and rewrite its snapshot.
#   4. Re-score the saved models on the validation run (comparison tab).
#   5. Export the in-browser playground models.
#   6. Validate and write the dashboard data, then typecheck, unit tests and build.
#
# Jobs of exploratory campaigns (for example the Shor suppression sweep) are in the
# export and in every chart that reads all jobs, but stay out of model training. See
# CAMPAIGN_ROLES in experiments/ml_dataset.py.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="$ROOT/.venv/bin/python"
[[ -x "$PYTHON" ]] || { echo "ERROR: Python venv not found at $PYTHON" >&2; exit 1; }

IONQ_ONLY=0; DO_EXPORT=0; SKIP_ML=0; DO_E2E=0; PREVIOUS_REV=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --ionq) IONQ_ONLY=1 ;;
    --export) DO_EXPORT=1 ;;
    --skip-ml) SKIP_ML=1 ;;
    --e2e) DO_E2E=1 ;;
    --previous) PREVIOUS_REV="${2:?--previous needs a git revision}"; shift ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

if [[ "$IONQ_ONLY" -eq 1 ]]; then
  if [[ "$DO_EXPORT" -eq 1 || "$SKIP_ML" -eq 1 || -n "$PREVIOUS_REV" ]]; then
    echo "Use --ionq alone or with --e2e" >&2
    exit 2
  fi
  [[ -s experiments/dataset_out/ionq-scaling-v1/dataset.csv ]] || {
    echo "Run python scripts/run.py ionq export first" >&2
    exit 1
  }
fi

mkdir -p "$ROOT/logs"
LOG_FILE="$ROOT/logs/refresh-dashboard-$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG_FILE") 2>&1

export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/mpl}"

START_ALL=$SECONDS
STEP=0
log() { printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"; }
step() {
  STEP=$((STEP + 1)); local title="$1"; shift
  local t0=$SECONDS
  echo ""; log "=== Step ${STEP}: ${title} ==="
  "$@"
  log "--- Step ${STEP} done ($((SECONDS - t0))s) ---"
}

# The previous export is whatever the snapshots were stamped against: HEAD while the new
# export is uncommitted, otherwise the commit before the one that changed the manifest.
previous_export() {
  local rev="$PREVIOUS_REV"
  if [[ -z "$rev" ]]; then
    if git diff --quiet HEAD -- experiments/dataset_out; then
      rev="$(git log -n 2 --format=%H -- experiments/dataset_out/dataset_manifest.json | tail -n 1)"
      [[ -n "$rev" ]] || { echo "ERROR: cannot find the previous export; pass --previous REV" >&2; return 1; }
    else
      rev="HEAD"
    fi
  fi
  local dir="$ROOT/logs/previous_export"
  rm -rf "$dir"; mkdir -p "$dir"
  git archive "$rev" experiments/dataset_out | tar -x -C "$dir"
  log "previous export taken from git revision $rev"
  PREVIOUS_DIR="$dir/experiments/dataset_out"
}

if [[ "$IONQ_ONLY" -eq 1 ]]; then
  log "Using recovered IonQ jobs and existing snapshots. Skipping retraining."
else
  if [[ "$DO_EXPORT" -eq 1 ]]; then
    step "Export experiments/dataset_out from local records" \
      "$PYTHON" -m experiments.dataset_export --out experiments/dataset_out
  fi

  restamp() {
    previous_export
    "$PYTHON" scripts/restamp_snapshots.py --previous "$PREVIOUS_DIR"
  }
  step "Verify the export only added rows; re-stamp estimation, decay, prospective snapshots" restamp

  if [[ "$SKIP_ML" -eq 1 ]]; then
    log "Skipping model retraining (--skip-ml)"
  else
    step "Retrain QAQS models (multi-provider) and rewrite training and validation snapshots" \
      "$PYTHON" -m experiments.ml_estimation --include-braket
  fi

  refresh_ionq_decay() {
    "$PYTHON" -m experiments.scalability_regression \
      --decay-only --no-plots \
      --tables experiments/dataset_out/ionq-scaling-v1 \
      --out report/braket-decay/Forte-Enterprise-1 \
      --metrics \
        a.num_qubits \
        a.depth \
        a.size \
        a.ComplexityMetrics.gate_based_metrics.two_qubit_count \
        a.StructuralMetrics.volume \
        a.BehavioralMetrics.program_communication
    "$PYTHON" dashboard/export_decay.py report/braket-decay/Forte-Enterprise-1/decay
  }
  if [[ -s experiments/dataset_out/ionq-scaling-v1/dataset.csv ]]; then
    step "Refresh IonQ Forte-Enterprise-1 decay snapshot" refresh_ionq_decay
  fi

  step "Refit execution-cost model and snapshot" "$PYTHON" -m experiments.qaqs_cost
  step "Re-score saved models on the validation run (comparison snapshot)" "$PYTHON" -m experiments.qaqs_compare
  step "Export in-browser playground models" "$PYTHON" dashboard/export_playground.py
fi
step "Validate tables and write dashboard data" "$PYTHON" dashboard/build.py
step "Dashboard typecheck, unit tests and production build" \
  bash -c 'cd dashboard && npm run check && npm test && npm run build'

if [[ "$DO_E2E" -eq 1 ]]; then
  step "Dashboard Playwright end-to-end tests" bash -c 'cd dashboard && npm run e2e'
fi

echo ""
log "Dashboard data and snapshots:"
"$PYTHON" - <<'PY'
import json
index = json.load(open("dashboard/public/data/index.json"))
print(f"  jobs: {len(index['jobs'])}")
if study := index.get("ionqValidation"):
    recovered = sum(p["group"] in {"new", "extrapolation"} for p in study["points"])
    print(f"  IonQ Enterprise: {study['training']} training, {recovered}/{study['planned']} validation")
    print(f"  IonQ Forte-1: {len(study['points']) - recovered} archived comparisons")
for key in ("decayReports", "estimationReports", "findingsEstimationReports", "prospectiveReports",
            "costReports", "comparisonReports"):
    print(f"  {key}: {len(index[key])}")
print(f"  playground: {bool(index['playgroundReports'])}")
PY
log "DONE in $((SECONDS - START_ALL))s. Log: $LOG_FILE"
if [[ "$IONQ_ONLY" -eq 1 ]]; then
  log "Review the IonQ export and campaign files with git status."
else
  log "Review with git status, then commit dashboard/experiments, report/ml_estimation and the export together."
fi
