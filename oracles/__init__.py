"""Dynamic quantum oracle factory for Deutsch-Jozsa and Bernstein-Vazirani algorithms."""

from oracles.bv_oracle import BVOracleSpec, create_bv_oracle
from oracles.dj_oracle import DJOracleSpec, create_dj_oracle

__all__ = [
    "DJOracleSpec",
    "BVOracleSpec",
    "create_dj_oracle",
    "create_bv_oracle",
]
