"""FastAPI backend, React build serving, and module integration tests."""

from __future__ import annotations

import importlib

from fastapi.testclient import TestClient
import pytest

from api.main import app


client = TestClient(app)


class TestModuleImports:
    """Verify every Python package and FastAPI module imports cleanly."""

    @pytest.mark.parametrize(
        "module_name",
        [
            "config",
            "config.settings",
            "oracles",
            "oracles.dj_oracle",
            "oracles.bv_oracle",
            "algorithms",
            "algorithms.deutsch_jozsa",
            "algorithms.bernstein_vazirani",
            "services",
            "services.simulator",
            "services.circuit_metrics",
            "services.experiment_service",
            "benchmarks",
            "benchmarks.classical_solver",
            "benchmarks.query_benchmark",
            "benchmarks.noise_tester",
            "visualizations",
            "visualizations.circuit_visualizer",
            "visualizations.histogram",
            "visualizations.charts",
            "api",
            "api.schemas",
            "api.main",
        ],
    )
    def test_module_imports(self, module_name: str) -> None:
        mod = importlib.import_module(module_name)
        assert mod is not None


class TestFastAPIEndpoints:
    """Verify all REST endpoints serving the React + TypeScript frontend."""

    def test_health_and_spa_serving(self) -> None:
        health = client.get("/api/health")
        assert health.status_code == 200
        payload = health.json()
        assert payload["status"] == "ok"
        assert payload["min_qubits"] == 2
        assert payload["max_qubits"] == 12

        spa = client.get("/")
        assert spa.status_code == 200
        assert "Quantum Oracle Lab" in spa.text

    def test_dj_endpoint_balanced_constant_and_invalid(self) -> None:
        bal = client.post("/api/dj/run", json={"case": "balanced", "n": 4, "shots": 1024, "seed": 42})
        assert bal.status_code == 200
        data_bal = bal.json()
        assert data_bal["quantum"]["classification"] == "Balanced"
        assert data_bal["quantum"]["all_zero_probability"] == pytest.approx(0.0)
        assert data_bal["quantum"]["oracle_queries"] == 1
        assert len(data_bal["quantum"]["circuit_ops_high"]) > 0
        assert len(data_bal["quantum"]["histogram_png_base64"]) > 100

        const = client.post("/api/dj/run", json={"case": "constant_1", "n": 4, "shots": 1024})
        assert const.status_code == 200
        assert const.json()["quantum"]["classification"] == "Constant"
        assert const.json()["quantum"]["all_zero_probability"] == pytest.approx(1.0)

        bad = client.post("/api/dj/run", json={"case": "unknown", "n": 4, "shots": 1024})
        assert bad.status_code == 400

    def test_bv_endpoint_one_shot_multi_shot_and_random(self) -> None:
        rand_res = client.get("/api/bv/random-secret?n=6")
        assert rand_res.status_code == 200
        assert len(rand_res.json()["secret_s"]) == 6

        one_shot = client.post("/api/bv/run", json={"secret_s": "101101", "shots": 1})
        assert one_shot.status_code == 200
        d1 = one_shot.json()
        assert d1["recovered_secret"] == "101101"
        assert d1["exact_match"] is True
        assert d1["oracle_queries"] == 1

        bad = client.post("/api/bv/run", json={"secret_s": "1021", "shots": 1024})
        assert bad.status_code == 400

    def test_oracle_preview_endpoint(self) -> None:
        dj = client.post("/api/oracle/preview", json={"algorithm": "Deutsch-Jozsa", "n": 3, "dj_case": "balanced"})
        assert dj.status_code == 200
        assert len(dj.json()["truth_table"]) == 8

        bv = client.post("/api/oracle/preview", json={"algorithm": "Bernstein-Vazirani", "secret_s": "101"})
        assert bv.status_code == 200
        assert bv.json()["reversed_secret"] == "101"
        assert bv.json()["cx_count"] == 2

    def test_benchmark_endpoint_analytical_and_empirical(self) -> None:
        resp = client.post(
            "/api/benchmark",
            json={"qubit_sizes": [2, 4, 6], "include_empirical": True, "shots": 64},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["rows"]) == 3
        assert len(data["charts_png_base64"]) == 5
        assert "dj_classical_queries" in data["csv_content"]

    def test_noise_endpoint_official_preset(self) -> None:
        resp = client.post(
            "/api/noise/run",
            json={
                "secret_s": "11111111",
                "cx_error_rate": 0.02,
                "shots": 2048,
                "seed": 42,
                "run_batch_mv": True,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["cx_gate_count"] == 8
        assert 0.8 < data["exact_recovery_probability"] < 1.0
        assert data["majority_vote"]["matches_secret"] is True
        assert data["batch_majority_vote"] is not None

    def test_explorer_endpoint(self) -> None:
        resp = client.post(
            "/api/explorer",
            json={"algorithm": "Bernstein-Vazirani", "n": 6, "dj_case": "balanced", "secret_s": "101101"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["metrics"]["cx_count"] == 4
        assert len(data["circuit_ops_decomposed"]) > 0
