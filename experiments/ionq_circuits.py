"""Forte width sweep. References have constant support even at 36 measured bits."""

import math

from qiskit import QuantumCircuit, qasm3, qpy
from qiskit_aer import AerSimulator

from experiments import aws_campaign as aws, aws_pilot_data as data, braket_study as study
from experiments.bv.bv_configs import BVExperimentConfig
from experiments.campaign_matrix import load_runner
from experiments.ghz.ghz_configs import GHZExperimentConfig
from experiments.phase_estimation.pe_configs import PEExperimentConfig
from experiments.qft.qft_configs import QFTExperimentConfig
from experiments.random_volumetric.rv_configs import RVExperimentConfig

# Width includes the unmeasured BV ancilla or PE eigenstate. Keep these
# extensions local so IBM and the original Braket registry stay frozen.
TRAIN = {
    "ghz": ("GHZ12", "GHZ24", "GHZ36"),
    "bv": ("BV11-ONES", "BV19-ONES", "BV27-ONES", "BV35-ONES"),
    "qft": ("SR12", "SR14", "SR16"),
    "pe": ("PE-T11", "PE-T13", "PE-T15", "PE-T17"),
    "grover": ("PAR6-S2-10", "PAR12-S2-10", "PAR18-S2-10"),
    "rv": ("RV12-D2", "RV24-D2", "RV36-D1"),
}
VALIDATION = {"ghz": "GHZ30", "bv": "BV11-ALT", "qft": "SR18", "rv": "RV36-D2"}
# Reuse the submitted programs, never the measurements, for Enterprise training.
ANCHORS = {"RV2-D2": "rv", "S3-1": "grover", "RV5-D10": "rv", "SR6": "qft", "GHZ10": "ghz"}
UNSEEN = ("H3-2", "SR4", "RV4-D8")
METRICS = {
    "QiskitMetrics",
    "ComplexityMetrics",
    "StructuralMetrics",
    "BehavioralMetrics",
    "ElementMetrics",
}


def circuit_inputs(algorithm, config_id):
    """Return the actual logical program, parameters, ideal labels and accepted labels."""
    if config_id not in TRAIN[algorithm] and VALIDATION.get(algorithm) != config_id:
        raise ValueError(f"Unscheduled IonQ circuit: {algorithm}/{config_id}")
    runner = load_runner(algorithm)
    if algorithm == "grover":
        # A monolithic width-36 search is far over the on-demand gate limit.
        # Each independent two-qubit search finds 10 exactly in one iteration.
        blocks = int(config_id.split("-")[0][3:])
        block = runner.create_circuit(runner.get_config("S2-10")).remove_final_measurements(
            inplace=False
        )
        circuit = QuantumCircuit(2 * blocks)
        for i in range(blocks):
            circuit.compose(block, [2 * i, 2 * i + 1], inplace=True)
        circuit.measure_all()
        label = "10" * blocks
        config = dict(
            config_id=config_id,
            num_qubits=2 * blocks,
            blocks=blocks,
            block_config="S2-10",
            experiment_type="parallel_search",
            expected_outcome=label,
        )
        return circuit, config, {label: 1.0}, [label]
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
        # Keep the IBM ±1 success criterion separate from the exact phase reference.
        value = int(cfg.expected_outcome, 2)
        accepted = [format(value + delta, f"0{n}b") for delta in (-1, 0, 1)]
    if not all(map(runner.create_success_criteria(cfg), accepted)):
        raise ValueError(f"Analytical labels disagree with the runner for {config_id}")
    return circuit, runner.get_config_description(cfg), reference, accepted


def verify_sparse(braket_circuit, action, mapping, reference, shots):
    """Bound output error using single-bit or GHZ pair marginals of the submitted QASM.

    For one ideal string, any error flips at least one measured bit. For GHZ,
    off-support mass requires a disagreement with bit zero. Its marginal also
    determines the split between the two strings up to that off-support mass.
    """
    # Qiskit needs the standard gate include and spells Braket's cnot as cx.
    source = action["source"].replace("OPENQASM 3.0;", 'OPENQASM 3.0;\ninclude "stdgates.inc";')
    parsed = qasm3.loads(source.replace("cnot ", "cx "))
    if data.measurement_map(parsed) != mapping:
        raise ValueError("OpenQASM measurement order changed")
    active = {
        parsed.find_bit(q).index
        for op in parsed.data
        if op.operation.name != "measure"
        for q in op.qubits
    }
    if active != set(range(parsed.num_qubits)) or not 12 <= len(active) <= 36:
        raise ValueError("Expected 12 to 36 active qubits without padding")
    gates = parsed.size() - len(mapping)
    if not 0 < gates <= 2000 or gates + len(mapping) != len(braket_circuit.instructions):
        raise ValueError(f"Invalid IonQ program size: {gates} gates")
    width = len(mapping)
    ghz = reference == {"0" * width: 0.5, "1" * width: 0.5}
    expected = next(iter(reference))
    if not ghz and (reference != {expected: 1.0} or len(expected) != width):
        raise ValueError("Unsupported sparse reference")
    body = parsed.remove_final_measurements(inplace=False)
    for i, qubit in enumerate(mapping):
        body.save_probabilities([mapping[0], qubit] if ghz and i else [qubit], label=str(i))
    simulator = AerSimulator(
        method="matrix_product_state",
        max_parallel_threads=1,
        enable_truncation=False,
        mps_sample_measure_algorithm="mps_apply_measure",
    )
    result = simulator.run(body, shots=1, seed_simulator=11).result().data()
    if ghz:
        error = abs(result["0"][0] - 0.5) + sum(
            result[str(i)][1] + result[str(i)][2] for i in range(1, width)
        )
    else:
        error = sum(result[str(i)][1 - int(bit)] for i, bit in enumerate(expected[::-1]))
    if not math.isfinite(error) or error > 1e-8:
        raise ValueError(f"Submitted OpenQASM failed the analytical output check: {error}")
    counts = simulator.run(parsed, shots=shots, seed_simulator=11).result().get_counts()
    if set(counts) - reference.keys() or sum(counts.values()) != shots:
        raise ValueError("Sampled outputs disagree with the sparse reference")
    return {
        "method": "analytic_reference_aer_mps_marginal_bound",
        "shots": shots,
        "counts": dict(counts),
        "max_probability_error": float(error),
        "active_qubits": sorted(active),
        "gates": gates,
    }


def archive():
    """Identify the eight completed Forte-1 tasks without reading observed targets."""
    manifest = aws.read_json(study.CAMPAIGN_DIR / "manifest.json")
    selected = dict.fromkeys(ANCHORS, "train") | dict.fromkeys(UNSEEN, "test")
    entries = {}
    for row in study.plan():
        config = row["config"]
        if row["vendor"] != "ionq" or selected.get(config) != row["split"]:
            continue
        path = study.task_directory(study.CAMPAIGN_DIR, row)
        p, j = aws.load(path)
        if (
            config in entries
            or j["prepared_hash"] != manifest["hashes"][row["key"]]
            or p["collection"] != row
            or p["config_id"] != config
            or p["device_arn"] != aws.IONQ_ARN
            or p["shots"] != 100
            or j["status"] != "completed"
            or aws.file_hash(path / "result.json") != j["result_hash"]
        ):
            raise ValueError(f"Invalid archived Forte-1 task: {path}")
        entries[config] = (row, path, p, j)
    if entries.keys() != selected.keys() or len(
        {j["task_arn"] for *_, j in entries.values()}
    ) != len(selected):
        raise ValueError("Incomplete or duplicated Forte-1 transfer set")
    return entries


def archive_identity(entries):
    return {
        row["key"]: dict(
            config=config,
            original_split=row["split"],
            group="seen_config" if config in ANCHORS else "unseen_config",
            task_arn=j["task_arn"],
            prepared_hash=j["prepared_hash"],
            result_hash=j["result_hash"],
        )
        for config, (row, _, _, j) in entries.items()
    }


def replay_program(entry, algorithm, config_id, shots):
    row, path, p, _ = entry
    if algorithm != row["algorithm"] or shots != p["shots"]:
        raise ValueError(f"Unexpected replay settings for {config_id}")
    with (path / "logical.qpy").open("rb") as source:
        (logical,) = qpy.load(source)
    with (path / "submitted.qpy").open("rb") as source:
        (submitted,) = qpy.load(source)
    built = data.compile_circuit(
        algorithm,
        p["algorithm_name"],
        p["config"],
        logical,
        p["reference"],
        p["success_set"],
        shots,
        False,
        data.verify_locally,
        compiled=submitted,
    )
    _, _, action, payload = built
    if (
        action != aws.read_json(path / "action.json")
        or payload["clbit_to_qubit"] != p["clbit_to_qubit"]
    ):
        raise ValueError(f"Archived OpenQASM or measurement order changed for {config_id}")
    active = {
        submitted.find_bit(q).index
        for op in submitted.data
        if op.operation.name != "measure"
        for q in op.qubits
    }
    if active != set(range(logical.num_qubits)):
        raise ValueError(f"Inactive wires in {config_id}")
    payload["local_check"].update(
        active_qubits=sorted(active), gates=submitted.size() - len(p["clbit_to_qubit"])
    )
    return built


def build_circuit(algorithm, config_id, shots, *, include_quantum_specific=True):
    if config_id in ANCHORS:
        built = replay_program(archive()[config_id], algorithm, config_id, shots)
    else:
        logical, config, reference, accepted = circuit_inputs(algorithm, config_id)
        built = data.compile_circuit(
            algorithm,
            load_runner(algorithm).algorithm_name,
            config,
            logical,
            reference,
            accepted,
            shots,
            include_quantum_specific,
            verify_sparse,
        )
    payload = built[-1]
    for group in ("logical_features", "submitted_qiskit_features"):
        if not METRICS.issubset(payload[group].get("qward_metrics", {})):
            raise ValueError(f"Incomplete {group} for {config_id}: {payload[group].get('reason')}")
    return built
