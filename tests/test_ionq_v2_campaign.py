"""Offline tests for the IonQ Forte-Enterprise-1 verbatim v2 campaign."""

from __future__ import annotations

from decimal import Decimal
import math

import numpy as np
import pytest
from braket.circuits import gates as braket_gates
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from experiments import ionq_v2_campaign as v2, ionq_verbatim_circuits as circuits


def test_v2_plan_counts_budget_and_smoke_probe() -> None:
    rows = v2.plan()
    assert len(rows) == 33
    train = [r for r in rows if r["split"] == "train"]
    val = [r for r in rows if r["split"] == "validation"]
    assert len(train) == 25
    assert len(val) == 8
    assert {r["group"] for r in val} == {"new", "extrapolation"}
    assert sum(r["group"] == "new" for r in val) == 6
    assert sum(r["group"] == "extrapolation" for r in val) == 2
    assert set(r["config"] for r in train).isdisjoint(r["config"] for r in val)
    assert len({r["algorithm"] for r in train}) == 6
    assert len({r["algorithm"] for r in val}) == 6
    assert rows[0]["config"] == "RV4-D2"
    assert v2.estimate(rows) == Decimal("273.90")


def test_verbatim_parser_matches_braket_native_unitaries() -> None:
    for phi in (0.0, 0.37, math.pi / 2, 4.12):
        qc_gpi = QuantumCircuit(1)
        qc_gpi.u(math.pi, phi, math.pi - phi, 0)
        np.testing.assert_allclose(Operator(qc_gpi).data, braket_gates.GPi(phi).to_matrix(), atol=1e-12)

        qc_gpi2 = QuantumCircuit(1)
        qc_gpi2.u(math.pi / 2, phi - math.pi / 2, math.pi / 2 - phi, 0)
        np.testing.assert_allclose(Operator(qc_gpi2).data, braket_gates.GPi2(phi).to_matrix(), atol=1e-12)

    qc_zz = QuantumCircuit(2)
    qc_zz.rzz(circuits.FIXED_ZZ_ANGLE, 0, 1)
    np.testing.assert_allclose(
        Operator(qc_zz).data, braket_gates.ZZ(circuits.FIXED_ZZ_ANGLE).to_matrix(), atol=1e-12
    )


def test_verbatim_linter_rejects_non_native_and_bad_angles() -> None:
    good = (
        "OPENQASM 3.0;\n"
        "bit[2] b;\n"
        "#pragma braket verbatim\n"
        "box{\n"
        "gpi2(0.0) $0;\n"
        "gpi(1.5707963267948966) $1;\n"
        "zz(1.5707963267948966) $0, $1;\n"
        "}\n"
        "b[0] = measure $0;\n"
        "b[1] = measure $1;\n"
    )
    parsed, summary = circuits.lint_and_parse_verbatim_qasm(good, [0, 1])
    assert parsed.num_qubits == 2 and summary["zz_gates"] == 1 and summary["one_qubit_gates"] == 2

    with pytest.raises(ValueError, match="Non-native"):
        circuits.lint_and_parse_verbatim_qasm(good.replace("gpi2(0.0) $0;", "h $0;"), [0, 1])

    with pytest.raises(ValueError, match="Unexpected ZZ angle"):
        circuits.lint_and_parse_verbatim_qasm(good.replace("zz(1.5707963267948966)", "zz(0.25)"), [0, 1])

    with pytest.raises(ValueError, match="verbatim pragma"):
        circuits.lint_and_parse_verbatim_qasm(good.replace("#pragma braket verbatim\n", ""), [0, 1])


@pytest.mark.parametrize(
    "algorithm,config_id,expected_method",
    [
        ("rv", "RV4-D2", "braket_local_simulator_exact_verbatim"),
        ("grover", "PAR2-S3-1", "braket_local_simulator_exact_verbatim"),
        ("ghz", "GHZ18", "verbatim_qasm_aer_mps_marginal_bound"),
    ],
)
def test_build_verbatim_circuit_offline(algorithm: str, config_id: str, expected_method: str) -> None:
    logical, compiled, action, payload = circuits.build_circuit(algorithm, config_id, shots=100)
    assert "#pragma braket verbatim" in action["source"]
    assert set(payload["braket_operations"]) <= {"gpi", "gpi2", "zz"}
    assert payload["native_isa_available"] is True
    assert payload["local_check"]["method"] == expected_method
    assert payload["local_check"]["max_probability_error"] < 1e-8
    assert compiled.num_qubits == logical.num_qubits
