"""Benchmark 4: model tidak stabil HARUS raise ValueError."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve


def run():
    print("=" * 72)
    print("BENCHMARK 4 — Model tidak stabil (harus error)")
    print("=" * 72)

    E = 23500e6
    A, I = 0.15, 0.001

    # 4a — hanya 1 roller (tidak restrain horizontal)
    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, 5, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, -10)],
        supports=[Support(0, 'roller')],
    )
    try:
        solve(model)
        raise AssertionError("4a: model tidak stabil tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] 4a — {e}")

    # 4b — tanpa tumpuan
    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, 5, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, 0)],
        supports=[],
    )
    try:
        solve(model)
        raise AssertionError("4b: model tanpa tumpuan tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] 4b — {e}")

    # 4c — elemen merujuk node hilang
    model = FrameModel(
        nodes=[Node(0, 0, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, 0)],
        supports=[Support(0, 'fixed')],
    )
    try:
        solve(model)
        raise AssertionError("4c: node hilang tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] 4c — {e}")

    # 4d — node awal = node akhir
    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, 5, 0)],
        elements=[Element(0, 0, 0, 'beam', E, A, I, 0)],
        supports=[Support(0, 'fixed')],
    )
    try:
        solve(model)
        raise AssertionError("4d: node n1=n2 tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] 4d — {e}")

    print("\n  ✓ BENCHMARK 4 PASSED\n")
