#!/usr/bin/env bash
# Offline end-to-end rebuild of multi-provider ML models, Braket decay reports,
# dashboard data/bundle, and verification checks with live timestamped logging.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="$ROOT/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  echo "ERROR: Python venv not found at $PYTHON" >&2
  exit 1
fi

mkdir -p "$ROOT/logs"
STAMP="$(date +%Y%m%d-%H%M%S)"
LOG_FILE="$ROOT/logs/rebuild-$STAMP.log"

# Stream all stdout/stderr to both terminal and logfile.
exec > >(tee -a "$LOG_FILE") 2>&1

export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/mpl}"

TOTAL_STEPS=6
STEP_NUM=0
START_ALL=$SECONDS

log() {
  printf '[%s] %s\n' "$(date '+%H:%M:%S')" "$*"
}

run_step() {
  STEP_NUM=$((STEP_NUM + 1))
  local title="$1"
  shift
  local t0=$SECONDS
  echo ""
  log "=== Step ${STEP_NUM}/${TOTAL_STEPS}: ${title} ==="
  "$@"
  local elapsed=$((SECONDS - t0))
  log "--- Done Step ${STEP_NUM}/${TOTAL_STEPS} (${elapsed}s) ---"
}

SKIP_ML=0
for arg in "$@"; do
  case "$arg" in
    --skip-ml) SKIP_ML=1 ;;
    *) echo "Unknown option: $arg (supported: --skip-ml)" >&2; exit 2 ;;
  esac
done

log "Starting offline rebuild (log: $LOG_FILE)"

if [[ "$SKIP_ML" -eq 1 ]]; then
  STEP_NUM=$((STEP_NUM + 1))
  log "=== Step ${STEP_NUM}/${TOTAL_STEPS}: Skipped ML estimation (--skip-ml) ==="
else
  run_step "Multi-provider ML estimation & validation scoring" \
    "$PYTHON" -m experiments.ml_estimation --include-braket
fi

run_braket_decay() {
  "$PYTHON" -m experiments.scalability_regression \
    --decay-only --no-plots \
    --tables experiments/dataset_out/braket-repetitions-v1 \
    --backend Cepheus-1-108Q \
    --out report/braket-decay/Cepheus-1-108Q \
    --metrics \
      a.num_qubits \
      a.depth \
      a.size \
      a.ComplexityMetrics.gate_based_metrics.two_qubit_count \
      a.StructuralMetrics.volume \
      a.BehavioralMetrics.program_communication \
      a.quantum_specific.entanglement_ratio
  "$PYTHON" dashboard/export_decay.py report/braket-decay/Cepheus-1-108Q/decay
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

run_step "Braket decay & scalability regression reports + dashboard decay export" \
  run_braket_decay

run_dashboard_data() {
  PYTHONPATH=. "$PYTHON" dashboard/export_playground.py
  "$PYTHON" dashboard/build.py
}

run_step "Export playground models & build dashboard data snapshots" \
  run_dashboard_data

run_step "Dashboard typecheck, unit tests, and production bundle" \
  bash -c 'cd dashboard && npm run check && npm test && npm run build'

run_step "Dashboard Playwright end-to-end tests" \
  bash -c 'cd dashboard && npm run e2e'

run_step "Print Stage 3 Rigetti prospective score summary" \
  "$PYTHON" scripts/run.py braket score

TOTAL_ELAPSED=$((SECONDS - START_ALL))
echo ""
log "ALL ${TOTAL_STEPS} STEPS SUCCEEDED in ${TOTAL_ELAPSED}s."
log "Full log saved to: $LOG_FILE"
