"""Runner untuk semua test desain R0.3."""
import sys
import importlib
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

TESTS = [
    'design_tests.test_beam_flexure',
    'design_tests.test_beam_shear',
    'design_tests.test_integration',
]


def main():
    print("\n" + "█" * 72)
    print("  ZSTRUCT R0.3 — Design Test Suite")
    print("  SNI 2847:2019 — Beam Flexure & Shear")
    print("█" * 72 + "\n")

    passed = failed = 0
    for name in TESTS:
        try:
            mod = importlib.import_module(name)
            if hasattr(mod, 'run'):
                mod.run()
            else:
                # panggil semua fungsi test_case_* dan test_*
                for attr in dir(mod):
                    if attr.startswith('test_'):
                        getattr(mod, attr)()
            passed += 1
        except Exception as e:
            print(f"\n✗ {name} FAILED: {e}\n")
            traceback.print_exc()
            failed += 1

    print("█" * 72)
    print(f"  RINGKASAN: {passed} passed, {failed} failed")
    print("█" * 72 + "\n")
    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
