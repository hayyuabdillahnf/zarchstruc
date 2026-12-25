"""ZARCHSTRUC — Comprehensive Verify."""
import sys
import importlib
from pathlib import Path


REQUIRED_IMPORTS = [
    'brand', 'presets',
    'engine.design.steel_profiles',
    'engine.design.steel_profiles_ext',
    'engine.design.steel_axial',
    'engine.design.steel_flexure',
    'engine.design.steel_combined',
    'engine.design.steel_truss',
    'engine.design.beam_flexure',
    'engine.design.beam_shear',
    'engine.design.column_pm',
    'engine.design.rule_of_thumb',
    'engine.design.whatif',
    'engine.design.options_generator',
    'engine.design.comparison',
    'engine.drawing.streamlit_viz',
    'engine.drawing.export',
]


def main():
    print("\n" + "█" * 72)
    print("  ZARCHSTRUC — Pre-Deploy Verification")
    print("█" * 72)
    failed = []
    for mod in REQUIRED_IMPORTS:
        try:
            importlib.import_module(mod)
            print(f"  ✓ {mod}")
        except Exception as e:
            print(f"  ✗ {mod} — {str(e)[:60]}")
            failed.append((mod, str(e)))

    print("\n" + "█" * 72)
    if not failed:
        print("  ✅ SEMUA IMPORT OK")
        print("  Siap: streamlit run app.py")
        return 0
    print(f"  ❌ {len(failed)} IMPORT GAGAL")
    for m, e in failed:
        print(f"     • {m}: {e[:60]}")
    return 1


if __name__ == '__main__':
    sys.exit(main())