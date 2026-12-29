"""Runner: jalankan semua benchmark ZSTRUCT R0.2."""
import sys
import importlib
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

BENCHMARKS = [
    'benchmarks.test_simple_beam',
    'benchmarks.test_portal_1bay',
    'benchmarks.test_lateral_load',
    'benchmarks.test_singular',
    'benchmarks.test_opensees',
    'benchmarks.test_equilibrium',
]


def main():
    print("\n" + "█" * 72)
    print("  ZSTRUCT R0.2 — Validation Suite")
    print("  Structural Analysis Engine · Direct Stiffness Method")
    print("█" * 72 + "\n")

    passed, failed, skipped = 0, 0, 0
    results = []

    for name in BENCHMARKS:
        try:
            mod = importlib.import_module(name)
            mod.run()
            passed += 1
            results.append((name, 'PASS'))
        except AssertionError as e:
            print(f"\n✗ {name} FAILED: {e}\n")
            failed += 1
            results.append((name, 'FAIL'))
        except Exception as e:
            print(f"\n✗ {name} ERROR: {e}\n")
            traceback.print_exc()
            failed += 1
            results.append((name, 'ERROR'))

    print("█" * 72)
    print("  RINGKASAN")
    print("█" * 72)
    for name, status in results:
        icon = '✓' if status == 'PASS' else '✗'
        print(f"  {icon}  {name:<40} [{status}]")
    print("-" * 72)
    print(f"  Total: {passed} passed, {failed} failed")
    print("█" * 72 + "\n")

    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
