"""Benchmark 4: model tidak stabil harus error."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve


def run():
    print("=" * 70)
    print("BENCHMARK 4 — Model tidak stabil (harus error)")
    print("=" * 70)

    E = 23500e6; A = 0.15; I = 0.001

    # Kasus 4a: hanya 1 tumpuan roller (tidak ada restraint horizontal)
    model = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, 5, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, -10)],
        supports=[Support(0, 'roller')],
    )
    try:
        solve(model)
        print("  [FAIL] Seharusnya error, tapi sukses")
        raise AssertionError("Model tidak stabil tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] Error terdeteksi: {e}")

    # Kasus 4b: tanpa tumpuan sama sekali
    model2 = FrameModel(
        nodes=[Node(0, 0, 0), Node(1, 5, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, 0)],
        supports=[],
    )
    try:
        solve(model2)
        print("  [FAIL] Seharusnya error (tanpa tumpuan)")
        raise AssertionError("Model tanpa tumpuan tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] Error terdeteksi: {e}")

    # Kasus 4c: elemen merujuk node yang tidak ada
    model3 = FrameModel(
        nodes=[Node(0, 0, 0)],
        elements=[Element(0, 0, 1, 'beam', E, A, I, 0)],
        supports=[Support(0, 'fixed')],
    )
    try:
        solve(model3)
        print("  [FAIL] Seharusnya error (node tidak ada)")
        raise AssertionError("Node hilang tidak terdeteksi")
    except ValueError as e:
        print(f"  [PASS] Error terdeteksi: {e}")

    print("\n  ✓ BENCHMARK 4 PASSED\n")


if __name__ == '__main__':
    run()
