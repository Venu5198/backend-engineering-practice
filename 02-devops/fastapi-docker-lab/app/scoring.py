"""Compute module kept in pure Python for dev and compiled via Cython in Task 4."""

import time


def is_compiled() -> bool:
    return __file__.endswith((".so", ".pyd"))


def compute_checksum(n: int = 100_000) -> dict:
    """Deterministic CPU loop to show pure-Python vs Cython-compiled execution."""
    n = max(1, min(int(n), 5_000_000))
    start = time.perf_counter()
    total = 0
    for i in range(n):
        total = (total + (i * i) % 97) % 1_000_000_007
    elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
    return {
        "n": n,
        "checksum": total,
        "elapsed_ms": elapsed_ms,
        "compiled": is_compiled(),
        "module_file": __file__.rsplit("/", 1)[-1].rsplit("\\", 1)[-1],
    }
