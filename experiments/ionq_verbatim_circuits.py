"""Verbatim IonQ Forte-Enterprise-1 circuit compiler, verifier, and v2 schedule.

Every circuit is compiled locally to IonQ Forte's hardware-native gate set
(``gpi``, ``gpi2``, ``zz(pi/2)``) and wrapped in ``#pragma braket verbatim``.
This prevents IonQ's cloud compiler from silently cancelling mirror circuits
(Random Volumetric), round-trip QFT circuits, or phase-estimation powers, so
submitted pre-runtime circuit metrics match physically executed gates 1-to-1.
"""

from __future__ import annotations

import json
import math
import re
from typing import Any

from braket.circuits import Circuit
from braket.circuits.serialization import (
    IRType,
    OpenQASMSerializationProperties,
    QubitReferenceType,
)
from braket.devices import LocalSimulator
from braket.ir.openqasm import Program
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import Barrier, Measure
from qiskit.transpiler import Target
from qiskit_aer import AerSimulator
from qiskit_braket_provider.providers.adapter import add_equivalences, to_braket
from qiskit_braket_provider.providers.gate_mappings import (
    _BRAKET_GATE_NAME_TO_QISKIT_GATE,
    _BRAKET_TO_QISKIT_NAMES,
)

from experiments import aws_pilot_data as data, dataset_features
from experiments.bv.bv_configs import BVExperimentConfig
from experiments.campaign_matrix import load_runner
from experiments.ghz.ghz_configs import GHZExperimentConfig
from experiments.phase_estimation.pe_configs import PEExperimentConfig
from experiments.qft.qft_configs import QFTExperimentConfig
from experiments.random_volumetric.rv_configs import RVExperimentConfig
from qward.metrics.circuit_error_prediction import circuit_hash

MAX_QUBITS = 36
MAX_GATES = 2000
EXACT_SIM_MAX_QUBITS = 12
FIXED_ZZ_ANGLE = math.pi / 2

# 25 training configs across all 6 families (3-36q, 5-112 native ZZ gates, ~16%-90% est. success).
# Shared qubit widths intentionally align for Compare Decay:
#   - 6, 12, 24, 36q across GHZ, Grover, and RV
#   - 6, 7, 8q across QFT and Phase Estimation (Fourier family)
TRAIN: dict[str, tuple[str, ...]] = {
    "ghz": ("GHZ6", "GHZ12", "GHZ24", "GHZ36"),
    "bv": ("BV6-ONES", "BV20-ONES", "BV35-ONES"),
    "grover": ("S3-1", "S4-1", "PAR6-S2-10", "PAR12-S2-10", "PAR18-S2-10"),
    "qft": ("SR4", "SR6", "SR7", "SR8"),
    "pe": ("PE-T5", "PE-T6", "PE-T7", "PE-T9"),
    "rv": ("RV4-D2", "RV6-D2", "RV12-D1", "RV24-D1", "RV36-D1"),
}

# 8 prospective validation configs (6 new = 1 per family, 2 extrapolation > training width).
# n = 8 >= 5 enables a genuine 95% cluster-bootstrap R^2 CI on Findings and Held-out results.
VALIDATION: tuple[tuple[str, str, str], ...] = (
    ("ghz", "GHZ18", "new"),
    ("bv", "BV18-ALT", "new"),
    ("grover", "PAR2-S3-1", "new"),
    ("qft", "SR5", "new"),
    ("pe", "PE-T8", "new"),
    ("rv", "RV12-D2", "new"),
    ("qft", "SR9", "extrapolation"),
    ("pe", "PE-T11", "extrapolation"),
)

METRICS = {
    "QiskitMetrics",
    "ComplexityMetrics",
    "StructuralMetrics",
    "BehavioralMetrics",
    "ElementMetrics",
}

_GATE_LINE_RE = re.compile(
    r"^(gpi|gpi2)\(([^)]+)\)\s+\$(\d+);$|^zz\(([^)]+)\)\s+\$(\d+),\s*\$(\d+);$"
)
_MEAS_LINE_RE = re.compile(r"^b\[(\d+)\]\s*=\s*measure\s+\$(\d+);$")

_NATIVE_TARGET: Target | None = None


def ionq_forte_target(num_qubits: int = MAX_QUBITS) -> Target:
    """Return the IonQ Forte native Qiskit Target (gpi, gpi2, rzz)."""
    global _NATIVE_TARGET
    add_equivalences()
    if _NATIVE_TARGET is None or _NATIVE_TARGET.num_qubits != num_qubits:
        target = Target(num_qubits=num_qubits)
        for bname in ("gpi", "gpi2", "zz"):
            target.add_instruction(
                _BRAKET_GATE_NAME_TO_QISKIT_GATE[bname],
                name=_BRAKET_TO_QISKIT_NAMES[bname],
            )
        target.add_instruction(Measure())
        target.add_instruction(Barrier(1))
        _NATIVE_TARGET = target
    return _NATIVE_TARGET


def _cx_to_rzz_pi2(circuit: QuantumCircuit) -> QuantumCircuit:
    """Replace every CX with exact RZZ(pi/2) + 1Q gates, preserving barriers."""
    out = QuantumCircuit(*circuit.qregs, *circuit.cregs)
    for inst in circuit.data:
        if inst.operation.name == "cx":
            c, t = inst.qubits
            out.h(t)
            out.rz(-math.pi / 2, c)
            out.rz(-math.pi / 2, t)
            out.rzz(FIXED_ZZ_ANGLE, c, t)
            out.h(t)
        else:
            out.append(inst.operation, inst.qubits, inst.clbits)
    return out


def _normalize_native_angles(circuit: QuantumCircuit) -> QuantumCircuit:
    """Wrap gpi/gpi2 turns into [0, 1) and verify all rzz angles equal pi/2."""
    out = QuantumCircuit(*circuit.qregs, *circuit.cregs)
    for inst in circuit.data:
        op = inst.operation
        if op.name in {"gpi", "gpi2"}:
            turns = float(op.params[0]) % 1.0
            if math.isclose(turns, 1.0, abs_tol=1e-12):
                turns = 0.0
            op = op.copy()
            op.params = [turns]
        elif op.name == "rzz":
            angle = float(op.params[0])
            if not math.isclose(angle, FIXED_ZZ_ANGLE, abs_tol=1e-9):
                raise ValueError(f"Expected fixed ZZ(pi/2) angle, got {angle}")
            op = op.copy()
            op.params = [FIXED_ZZ_ANGLE]
        out.append(op, inst.qubits, inst.clbits)
    return out


def compile_verbatim(circuit: QuantumCircuit, seed: int = 11):
    """Compile a logical circuit to IonQ Forte native gates inside a verbatim box.

    1. Optimize in ``[u, cx]`` at opt=3 while preserving barriers (so mirror circuits
       like RV and round-trip QFT do not cancel across their barrier boundaries).
    2. Replace every ``cx`` with exact ``rzz(pi/2)`` + 1Q gates and consolidate
       adjacent 1Q gates into minimal ``u`` instructions.
    3. Translate ``u`` directly into IonQ native ``gpi`` / ``gpi2`` with zero extra
       2Q gates, strip Qiskit barriers, and serialize inside ``#pragma braket verbatim``
       using physical qubits ``$0 .. $N-1``.
    """
    data.measurement_map(circuit)
    opt = transpile(circuit, basis_gates=["u", "cx"], optimization_level=3, seed_transpiler=seed)
    rzz_qc = _cx_to_rzz_pi2(opt)
    merged = transpile(rzz_qc, basis_gates=["u", "rzz"], optimization_level=1, seed_transpiler=seed)
    native = transpile(
        merged,
        target=ionq_forte_target(max(MAX_QUBITS, circuit.num_qubits)),
        optimization_level=0,
        seed_transpiler=seed,
    )
    native = _normalize_native_angles(native)
    native.data = [inst for inst in native.data if inst.operation.name != "barrier"]
    mapping = data.measurement_map(native)

    braket_circuit = to_braket(native, verbatim=True)
    translated_mapping = [
        int(i.target[0]) for i in braket_circuit.instructions if i.operator.name == "Measure"
    ]
    if translated_mapping != mapping:
        raise ValueError("Braket verbatim adapter changed the compiled measurement mapping")
    props = OpenQASMSerializationProperties(qubit_reference_type=QubitReferenceType.PHYSICAL)
    action = json.loads(braket_circuit.to_ir(IRType.OPENQASM, serialization_properties=props).json())
    return native, braket_circuit, action


def lint_and_parse_verbatim_qasm(
    source: str, expected_mapping: list[int]
) -> tuple[QuantumCircuit, dict[str, Any]]:
    """Strictly validate IonQ Forte verbatim OpenQASM 3.0 and parse back to Qiskit.

    Enforces:
    - Single ``#pragma braket verbatim`` ``box{ ... }`` containing only ``gpi``, ``gpi2``,
      and ``zz(pi/2)`` on physical qubits ``$0 .. $35``.
    - Measurements strictly outside the verbatim box matching ``expected_mapping``.
    - Gate count within IonQ Forte's on-demand limit.
    """
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if not lines or lines[0] != "OPENQASM 3.0;":
        raise ValueError("Verbatim program must begin with OPENQASM 3.0;")
    if sum(line == "#pragma braket verbatim" for line in lines) != 1:
        raise ValueError("Expected exactly one #pragma braket verbatim pragma")

    bit_match = re.fullmatch(r"bit\[(\d+)\]\s+b;", lines[1]) if len(lines) > 1 else None
    if not bit_match:
        raise ValueError(f"Expected classical register declaration, got: {lines[1:2]}")
    num_clbits = int(bit_match.group(1))
    if num_clbits != len(expected_mapping):
        raise ValueError("Classical register width does not match measurement mapping")

    in_box = False
    saw_box = False
    gates_ops: list[tuple[str, tuple[float, ...], tuple[int, ...]]] = []
    meas_map: dict[int, int] = {}
    active_qubits: set[int] = set()
    i = 2
    while i < len(lines):
        line = lines[i]
        if line == "#pragma braket verbatim":
            if saw_box or i + 1 >= len(lines) or lines[i + 1] != "box{":
                raise ValueError("Malformed verbatim box header")
            in_box = True
            saw_box = True
            i += 2
            continue
        if in_box:
            if line == "}":
                in_box = False
                i += 1
                continue
            m = _GATE_LINE_RE.fullmatch(line)
            if not m:
                raise ValueError(f"Non-native or invalid instruction inside verbatim box: {line}")
            if m.group(1):
                name, angle, q0 = m.group(1), float(m.group(2)), int(m.group(3))
                if not math.isfinite(angle):
                    raise ValueError(f"Non-finite angle in {line}")
                gates_ops.append((name, (angle,), (q0,)))
                active_qubits.add(q0)
            else:
                angle, q0, q1 = float(m.group(4)), int(m.group(5)), int(m.group(6))
                if not math.isclose(angle, FIXED_ZZ_ANGLE, abs_tol=1e-7):
                    raise ValueError(f"Unexpected ZZ angle in verbatim box: {line}")
                if q0 == q1:
                    raise ValueError(f"Invalid two-qubit self-target: {line}")
                gates_ops.append(("zz", (angle,), (q0, q1)))
                active_qubits.update((q0, q1))
        else:
            mm = _MEAS_LINE_RE.fullmatch(line)
            if not mm:
                raise ValueError(f"Unexpected instruction outside verbatim box: {line}")
            c_idx, q_idx = int(mm.group(1)), int(mm.group(2))
            if c_idx in meas_map:
                raise ValueError(f"Duplicate measurement for classical bit {c_idx}")
            meas_map[c_idx] = q_idx
        i += 1

    if in_box or not saw_box:
        raise ValueError("Unclosed or missing verbatim box")
    parsed_mapping = [meas_map[c] for c in range(num_clbits)]
    if parsed_mapping != expected_mapping:
        raise ValueError("Verbatim OpenQASM measurement order differs from compiled mapping")

    num_qubits = max(max(active_qubits, default=-1), max(parsed_mapping, default=-1)) + 1
    if active_qubits != set(range(num_qubits)) or not 2 <= num_qubits <= MAX_QUBITS:
        raise ValueError(f"Expected 2..{MAX_QUBITS} contiguous active qubits, got {sorted(active_qubits)}")
    if not 0 < len(gates_ops) <= MAX_GATES:
        raise ValueError(f"Gate count {len(gates_ops)} exceeds IonQ verbatim limit {MAX_GATES}")

    # Reconstruct an exact Qiskit circuit using analytical U/RZZ equivalents of GPi/GPi2/ZZ.
    parsed = QuantumCircuit(num_qubits, num_clbits)
    zz_count = 0
    for name, params, qubits in gates_ops:
        if name == "gpi":
            phi = params[0]
            parsed.u(math.pi, phi, math.pi - phi, qubits[0])
        elif name == "gpi2":
            phi = params[0]
            parsed.u(math.pi / 2, phi - math.pi / 2, math.pi / 2 - phi, qubits[0])
        else:
            parsed.rzz(params[0], qubits[0], qubits[1])
            zz_count += 1
    for c_idx, q_idx in enumerate(parsed_mapping):
        parsed.measure(q_idx, c_idx)

    summary = {
        "active_qubits": sorted(active_qubits),
        "gates": len(gates_ops),
        "zz_gates": zz_count,
        "one_qubit_gates": len(gates_ops) - zz_count,
    }
    return parsed, summary


def verify_verbatim(
    braket_circuit: Circuit,
    action: dict[str, Any],
    mapping: list[int],
    reference: dict[str, float],
    shots: int,
) -> dict[str, Any]:
    """Verify the frozen verbatim OpenQASM 3.0 program via LocalSimulator or Aer MPS."""
    parsed, summary = lint_and_parse_verbatim_qasm(action["source"], mapping)
    num_qubits = len(summary["active_qubits"])

    if num_qubits <= EXACT_SIM_MAX_QUBITS:
        # Execute the exact verbatim OpenQASM Program directly on Braket LocalSimulator.
        unitary = Circuit([i for i in braket_circuit.instructions if i.operator.name != "Measure"])
        unitary.probability(target=mapping)
        probs = LocalSimulator().run(unitary, shots=0).result().values[0]
        actual = {format(idx, f"0{len(mapping)}b")[::-1]: float(p) for idx, p in enumerate(probs)}
        expected = {k.replace(" ", ""): v for k, v in reference.items()}
        error = max(abs(actual.get(k, 0.0) - expected.get(k, 0.0)) for k in actual.keys() | expected.keys())
        if error > 1e-8:
            raise ValueError(f"Verbatim OpenQASM changed ideal distribution: max error {error}")
        sampled = LocalSimulator().run(Program(**action), shots=shots).result()
        counts = data.normalize_counts(
            dict(sampled.measurement_counts), list(sampled.measured_qubits), mapping, shots
        )
        return {
            "method": "braket_local_simulator_exact_verbatim",
            "shots": shots,
            "counts": counts,
            "max_probability_error": float(error),
            **summary,
        }

    # For wide circuits (> 12 qubits), verify analytical sparse output via exact Aer MPS.
    width = len(mapping)
    ghz = reference == {"0" * width: 0.5, "1" * width: 0.5}
    expected_str = next(iter(reference))
    if not ghz and (reference != {expected_str: 1.0} or len(expected_str) != width):
        raise ValueError(f"Wide verbatim circuit requires exact sparse reference: {width}q")
    body = parsed.remove_final_measurements(inplace=False)
    for idx, qubit in enumerate(mapping):
        body.save_probabilities([mapping[0], qubit] if ghz and idx else [qubit], label=str(idx))
    simulator = AerSimulator(
        method="matrix_product_state",
        max_parallel_threads=1,
        enable_truncation=False,
        mps_sample_measure_algorithm="mps_apply_measure",
    )
    result = simulator.run(body, shots=1, seed_simulator=11).result().data()
    if ghz:
        error = abs(result["0"][0] - 0.5) + sum(
            result[str(idx)][1] + result[str(idx)][2] for idx in range(1, width)
        )
    else:
        error = sum(result[str(idx)][1 - int(bit)] for idx, bit in enumerate(expected_str[::-1]))
    if not math.isfinite(error) or error > 1e-8:
        raise ValueError(f"Verbatim OpenQASM failed Aer MPS check: error={error}")
    counts = simulator.run(parsed, shots=shots, seed_simulator=11).result().get_counts()
    if set(counts) - reference.keys() or sum(counts.values()) != shots:
        raise ValueError("Sampled verbatim outputs disagree with sparse reference")
    return {
        "method": "verbatim_qasm_aer_mps_marginal_bound",
        "shots": shots,
        "counts": dict(counts),
        "max_probability_error": float(error),
        **summary,
    }


def scheduled_configs() -> dict[str, set[str]]:
    by_alg: dict[str, set[str]] = {alg: set(cfgs) for alg, cfgs in TRAIN.items()}
    for alg, cfg, _ in VALIDATION:
        by_alg.setdefault(alg, set()).add(cfg)
    return by_alg


def circuit_inputs(algorithm: str, config_id: str):
    """Build logical Qiskit circuit, config metadata, ideal reference, and accepted labels."""
    allowed = scheduled_configs()
    if config_id not in allowed.get(algorithm, set()):
        raise ValueError(f"Unscheduled IonQ v2 circuit: {algorithm}/{config_id}")
    runner = load_runner(algorithm)
    if algorithm == "grover":
        if config_id.startswith("PAR"):
            prefix, block_cfg_id = config_id.split("-", 1)
            blocks = int(prefix[3:])
            block_cfg = runner.get_config(block_cfg_id)
            block = runner.create_circuit(block_cfg).remove_final_measurements(inplace=False)
            block_ref = runner.get_reference(block_cfg)
            block_acc = dataset_features.success_labels(
                runner.create_circuit(block_cfg), runner.create_success_criteria(block_cfg)
            )
            bw = block.num_qubits
            circuit = QuantumCircuit(bw * blocks)
            for idx in range(blocks):
                circuit.compose(block, list(range(bw * idx, bw * (idx + 1))), inplace=True)
            circuit.measure_all()
            if len(block_ref) == 1:
                only = next(iter(block_ref))
                reference = {only * blocks: 1.0}
                accepted = [only * blocks]
            else:
                # Cartesian product for small parallel non-exact Grover (e.g., PAR2-S3-1, 6 qubits).
                reference = {"": 1.0}
                for _ in range(blocks):
                    reference = {
                        b_hi + b_lo: p_hi * p_lo
                        for b_lo, p_lo in reference.items()
                        for b_hi, p_hi in block_ref.items()
                    }
                accepted = ["".join(reversed([block_acc[0]] * blocks))]
            config = dict(
                config_id=config_id,
                num_qubits=bw * blocks,
                blocks=blocks,
                block_config=block_cfg_id,
                experiment_type="parallel_search",
                expected_outcome=accepted[0],
            )
            return circuit, config, reference, accepted
        cfg = runner.get_config(config_id)
        circuit = runner.create_circuit(cfg)
        reference = runner.get_reference(cfg)
        accepted = dataset_features.success_labels(circuit, runner.create_success_criteria(cfg))
        return circuit, runner.get_config_description(cfg), reference, accepted
    if algorithm == "ghz":
        cfg = GHZExperimentConfig(config_id, int(config_id[3:]))
        reference = dict.fromkeys(cfg.expected_outcomes, 0.5)
    elif algorithm == "bv":
        width, pattern = config_id[2:].split("-")
        n = int(width)
        secret = "1" * n if pattern == "ONES" else ("10" * n)[:n]
        cfg = BVExperimentConfig(config_id, n, secret)
        reference = {cfg.expected_outcome: 1.0}
    elif algorithm == "pe":
        n = int(config_id[4:])
        cfg = PEExperimentConfig(config_id, "t_gate", n, 1 / 8)
        reference = {cfg.expected_outcome: 1.0}
    elif algorithm == "qft":
        n = int(config_id[2:])
        cfg = QFTExperimentConfig(
            config_id, "scalability_roundtrip", n, "roundtrip", input_state=("0110" * n)[:n]
        )
        reference = {cfg.input_state: 1.0}
    else:
        n, depth = map(int, config_id[2:].split("-D"))
        cfg = RVExperimentConfig(config_id, n, depth, seed=42)
        reference = {cfg.expected_outcome: 1.0}
    circuit = runner.create_circuit(cfg)
    accepted = list(reference)
    if algorithm == "pe":
        value = int(cfg.expected_outcome, 2)
        accepted = [format(value + delta, f"0{n}b") for delta in (-1, 0, 1)]
    if not all(map(runner.create_success_criteria(cfg), accepted)):
        raise ValueError(f"Analytical labels disagree with runner for {config_id}")
    return circuit, runner.get_config_description(cfg), reference, accepted


def build_circuit(algorithm: str, config_id: str, shots: int, *, include_quantum_specific: bool = False):
    """Build, verbatim-compile, verify, and extract QWARD features for an IonQ v2 circuit."""
    logical, config, reference, accepted = circuit_inputs(algorithm, config_id)
    logical_mapping = data.measurement_map(logical)
    compiled, braket_circuit, action = compile_verbatim(logical, seed=11)
    mapping = data.measurement_map(compiled)
    local_check = verify_verbatim(braket_circuit, action, mapping, reference, shots)
    payload = {
        "algorithm": algorithm,
        "algorithm_name": load_runner(algorithm).algorithm_name,
        "config_id": config["config_id"],
        "config": config,
        "logical_circuit_hash": circuit_hash(logical),
        "clbit_to_qubit": mapping,
        "logical_clbit_to_qubit": logical_mapping,
        "reference": reference,
        "success_set": accepted,
        "optimization_level": 3,
        "seed_transpiler": 11,
        "compiler_policy": "Qiskit [u,cx] opt=3 (barriers preserved) -> exact IonQ native [gpi,gpi2,zz(pi/2)] verbatim box",
        "native_isa_available": True,
        "physical_mapping": list(range(compiled.num_qubits)),
        "logical_features": dataset_features.logical_features(
            logical, include_quantum_specific=include_quantum_specific
        ),
        "submitted_qiskit_features": dataset_features.isa_features(compiled),
        "braket_operations": sorted(
            {
                i.operator.name.lower()
                for i in braket_circuit.instructions
                if i.operator.name not in {"Measure", "StartVerbatimBox", "EndVerbatimBox"}
            }
        ),
        "local_check": local_check,
    }
    for group in ("logical_features", "submitted_qiskit_features"):
        if not METRICS.issubset(payload[group].get("qward_metrics", {})):
            raise ValueError(f"Incomplete {group} for {config_id}: {payload[group].get('reason')}")
    return logical, compiled, action, payload
