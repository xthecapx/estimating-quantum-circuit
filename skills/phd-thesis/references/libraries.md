# Libraries and environment

## QWARD (`~/Documents/code/qiskit-qward`)

QWARD is the user's library. The thesis installs a **published** version pinned in `THESIS/pyproject.toml` (`qiskit-qward==0.30.0` at the snapshot). The sibling checkout is ahead of that version (`qward/VERSION.txt`). Check which version the code imports:

```sh
.venv/bin/python -c "import qward; print(qward.__version__, qward.__file__)"
```

| Module | Contents |
|---|---|
| `qward/scanner.py` | `Scanner`: runs several metric classes on a circuit and returns DataFrames |
| `qward/metrics/` | Pre-runtime: `qiskit_metrics`, `complexity_metrics`, `structural_metrics`, `behavioral_metrics`, `element_metrics`, `quantum_specific_metrics`. Post-runtime: `differential_success_rate` (DSR), `fidelity_metrics`, `histogram_assessment`, `output_screening`, `circuit_performance`. Hardware: `backend_calibration`, `gate_error_characterization`, `circuit_error_prediction` (M1/M2 baselines) |
| `qward/algorithms/` | Circuit factories: `ghz`, `bernstein_vazirani`, `grover`, `qft`, `phase_estimation`, `v_tp`, `random_volumetric`, `shor`, plus `executor`, `experiment` |
| `qward/schemas/` | Pydantic result schemas with `to_flat_dict()` |
| `qward/qaqs/` | Thesis inference: frozen models as JSON, NumPy only |
| `qward/examples/papers/` | Older paper experiments, plotting, and data (prior evidence only) |

The thesis repository's `experiments/<algo>/` adds its own `*_configs.py` and `*_ibm.py` on top of the QWARD factories. Success sets and references are defined there.

### `qward.qaqs`

```python
from qward.qaqs import predict, compute_footprint, available_models, model_card, calculate_braket_cost
result = predict(circuit, backend)        # real IBM backend, FakeFez(), or "Cepheus-1-108Q" / None
result.footprint                          # pre-runtime metrics
result.quality["ibm_fez/success"]         # prediction with its validation score
result.quality["Cepheus-1-108Q/tvd"]      # Rigetti Cepheus-1-108Q prediction (portable basis)
result.quality["pooled/hellinger"]        # cross-chip pooled model (validates on unseen Marrakesh)
result.cost                               # IBM billed QPU time and resource units (RU, per-chip)
result.braket_cost                        # exact AWS Braket on-demand USD price
```

Models (snapshot 2026-12-02): 25 circuit-footprint quality models across 5 scopes (`ibm_fez`, `ibm_kingston`, `Cepheus-1-108Q`, `provider_ibm`, `pooled`) × 5 targets (`success`, `hellinger`, `tvd`, `dsr`, `success_adj`) — no calibration `mixed_submit` models — plus the updated IBM `HybridCostModel` (per-chip offsets for Fez/Kingston/Marrakesh + unseen-chip fallback, 1,024-shot residual gating, optional USD `price_per_ru`) and exact AWS Braket calculator (`Cepheus-1-108Q`, `Forte-1`). Pure-NumPy inference supports Ridge, RBF SVR, RF, GBR, LightGBM, XGBoost, and Stacking ensembles. The footprint is barrier-sensitive: every training circuit had a barrier, so `predict()` adds one if missing. Rigetti models compile locally to portable Qiskit gates (`rx, ry, rz, cx, x, h, id`) with barriers stripped after transpilation. Exported by `THESIS/scripts/export_qaqs_models.py` and parity-tested against sklearn, XGBoost, and LightGBM. QWARD 1.0.0 is not released yet. The user releases it.

### Rules for QWARD

- Prefer QWARD-native APIs (`Scanner`, metric classes) over reimplementing metrics.
- Do not change QWARD's public API for a paper or analysis task unless the user asks. Paper repositories reference QWARD by recorded revision and source hashes (`qward_reference.json`, `provenance/source.json`).
- QWARD has its own `CLAUDE.md` and `AGENTS.md`. Follow them inside that repository.

## Other libraries

The QAQS pipeline uses pandas, NumPy, scikit-learn, XGBoost, LightGBM, and SHAP (see `THESIS/pyproject.toml` and `.venv`). Hardware access uses `qiskit-ibm-runtime` and Amazon Braket. The dashboard uses Node 22.12+, Svelte 5, Vite, ECharts 6, Zustand, Vitest, and Playwright. Papers use LaTeX with `latexmk`. The DSR and representational-analysis papers use the Springer Nature `sn-jnl` class.

## Environment setup

```sh
cd ~/Documents/code/estimating-quantum-circuit
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -e '.[dev]'
```

Python 3.11 or newer. The paper repositories record Python 3.13.3 and have their own `requirements.txt`.
