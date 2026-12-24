"""Unit and API tests for exact step-by-step statevector & reduced Bloch tracing."""

from __future__ import annotations

import numpy as np
from fastapi.testclient import TestClient
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace

from api.main import app
from algorithms.bernstein_vazirani import build_bernstein_vazirani_circuit
from algorithms.deutsch_jozsa import build_deutsch_jozsa_circuit
from oracles.dj_oracle import create_dj_oracle
from services.state_stepper import _reduced_bloch_vector, trace_circuit_execution


class TestReducedBlochPhysics:
    def test_single_qubit_pure_states_and_y_sign(self) -> None:
        # |0>, |1>, |+>, |->, |+i>, |-i>
        cases = [
            (Statevector.from_label("0"), (0.0, 0.0, 1.0), "|0⟩"),
            (Statevector.from_label("1"), (0.0, 0.0, -1.0), "|1⟩"),
            (Statevector.from_label("+"), (1.0, 0.0, 0.0), "|+⟩"),
            (Statevector.from_label("-"), (-1.0, 0.0, 0.0), "|−⟩"),
            (Statevector.from_label("r"), (0.0, 1.0, 0.0), "|+i⟩"),
            (Statevector.from_label("l"), (0.0, -1.0, 0.0), "|−i⟩"),
        ]
        for sv, (ex, ey, ez), label in cases:
            bv = _reduced_bloch_vector(np.asarray(sv.data), 1, 0, 1)
            assert np.isclose(bv["rx"], ex, atol=1e-4)
            assert np.isclose(bv["ry"], ey, atol=1e-4)
            assert np.isclose(bv["rz"], ez, atol=1e-4)
            assert np.isclose(bv["radius"], 1.0, atol=1e-4)
            assert np.isclose(bv["purity"], 1.0, atol=1e-4)
            assert bv["is_mixed"] is False
            assert bv["state_label"] == label

    def test_bell_state_produces_maximally_mixed_reduced_bloch_vectors(self) -> None:
        qc = QuantumCircuit(2)
        qc.h(0)
        qc.cx(0, 1)
        sv = Statevector.from_instruction(qc)
        trace = trace_circuit_execution(qc, n_input_qubits=2)

        final_step = trace["steps"][-1]
        for q in (0, 1):
            bv = final_step["bloch_vectors"][q]
            # Verify against Qiskit's own partial_trace
            rho = partial_trace(sv, [1 - q]).data
            assert np.isclose(bv["rx"], float(np.real(2 * rho[0, 1])), atol=1e-4)
            assert np.isclose(bv["ry"], float(np.real(-2 * np.imag(rho[0, 1]))), atol=1e-4)
            assert np.isclose(bv["rz"], float(np.real(rho[0, 0] - rho[1, 1])), atol=1e-4)
            assert bv["radius"] == 0.0
            assert bv["purity"] == 0.5
            assert bv["is_mixed"] is True
            assert bv["p0"] == 0.5 and bv["p1"] == 0.5

    def test_dj_and_bv_final_probabilities_match_theory(self) -> None:
        spec_const = create_dj_oracle("constant_1", 3)
        qc_const, _, _ = build_deutsch_jozsa_circuit(spec_const, 3)
        t_const = trace_circuit_execution(qc_const, n_input_qubits=3)
        final_const = t_const["steps"][-1]["input_probabilities"]
        assert final_const == [{"bitstring": "000", "probability": 1.0}]

        spec_bal = create_dj_oracle("balanced", 3, seed=42)
        qc_bal, _, _ = build_deutsch_jozsa_circuit(spec_bal, 3)
        t_bal = trace_circuit_execution(qc_bal, n_input_qubits=3)
        final_bal = {x["bitstring"]: x["probability"] for x in t_bal["steps"][-1]["input_probabilities"]}
        assert final_bal.get("000", 0.0) == 0.0

        qc_bv, _ = build_bernstein_vazirani_circuit("1010")
        t_bv = trace_circuit_execution(qc_bv, n_input_qubits=4)
        assert t_bv["steps"][-1]["input_probabilities"] == [{"bitstring": "1010", "probability": 1.0}]

    def test_explorer_trace_endpoint_valid_and_invalid(self) -> None:
        client = TestClient(app)
        res_dj = client.post(
            "/api/explorer/trace",
            json={"algorithm": "Deutsch-Jozsa", "n": 3, "dj_case": "balanced", "secret_s": "101"},
        )
        assert res_dj.status_code == 200
        data = res_dj.json()
        assert data["total_qubits"] == 4
        assert len(data["steps"]) == len(data["circuit_ops"]) + 1
        assert data["steps"][0]["gate_name"] == "init"

        res_bv = client.post(
            "/api/explorer/trace",
            json={"algorithm": "Bernstein-Vazirani", "n": 4, "dj_case": "balanced", "secret_s": "1101"},
        )
        assert res_bv.status_code == 200
        assert res_bv.json()["steps"][-1]["input_probabilities"] == [{"bitstring": "1101", "probability": 1.0}]

        res_bad = client.post(
            "/api/explorer/trace",
            json={"algorithm": "Bernstein-Vazirani", "n": 4, "dj_case": "balanced", "secret_s": "10a"},
        )
        assert res_bad.status_code == 400
