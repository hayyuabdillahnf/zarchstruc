"""Jalankan semua benchmark ZSTRUCT R0.2 secara berurutan."""
import sys
import importlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

BENCHMARKS = [
    'benchmarks.test_simple_beam',
    'benchmarks.test_portal_1bay',
    'benchmarks.test_lateral_load',
    'benchmarks.test_singular',
    'benchmarks.test_opensees',
]


def main():
    print("\n" + "█" * 70)
    print("  ZSTRUCT R0.2 — Validation Suite")
    print("█" * 70 + "\n")

    passed = 0
    failed = 0
    for name in BENCHMARKS:
        try:
            mod = importlib.import_module(name)
            mod.run()
            passed += 1
        except Exception as e:
            print(f"\n✗ {name} FAILED: {e}\n")
            failed += 1

    print("=" * 70)
    print(f"  Ringkasan: {passed} passed, {failed} failed")
    print("=" * 70)
    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
