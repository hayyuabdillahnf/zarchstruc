"""Benchmark 5: cross-check ZSTRUCT vs OpenSeesPy."""
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close


def run():
    print("=" * 70)
    print("BENCHMARK 5 — ZSTRUCT vs OpenSeesPy")
    print("=" * 70)

    try:
        import openseespy.opensees as ops
    except ImportError:
        print("  [SKIP] OpenSeesPy tidak terinstal. pip install openseespy")
        return

    # --- Kasus: portal 1 bentang 2 lantai, jepit, UDL di balok ---
    L, H = 6.0, 3.5
    E = 23500e6  # kPa
    Ab, Ib = 0.30*0.50, 0.30*0.50**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12
    w = -12.0  # kN/m

    # --- ZSTRUCT ---
    zs_model = FrameModel(
        nodes=[
            Node(0, 0, 0), Node(1, L, 0),
            Node(2, 0, H), Node(3, L, H),
            Node(4, 0, 2*H), Node(5, L, 2*H),
        ],
        elements=[
            Element(0, 0, 2, 'col',  E, Ac, Ic, 0),
            Element(1, 1, 3, 'col',  E, Ac, Ic, 0),
            Element(2, 2, 4, 'col',  E, Ac, Ic, 0),
            Element(3, 3, 5, 'col',  E, Ac, Ic, 0),
            Element(4, 2, 3, 'beam', E, Ab, Ib, w),
            Element(5, 4, 5, 'beam', E, Ab, Ib, w),
        ],
        supports=[Support(0, 'fixed'), Support(1, 'fixed')],
    )
    zs = solve(zs_model)

    # --- OpenSeesPy ---
    ops.wipe()
    ops.model('basic', '-ndm', 2, '-ndf', 3)

    for n in zs_model.nodes:
        ops.node(n.id, n.x, n.y)

    ops.fix(0, 1, 1, 1)
    ops.fix(1, 1, 1, 1)

    # Konversi satuan: ZSTRUCT pakai kN, m. OpenSees default bebas,
    # asalkan konsisten. Kita pakai kN, m.
    E_kNm2 = E  # kPa = kN/m²
    # Tapi OpenSees 'Elastic' butuh E (kPa), A, I — sama.

    for el in zs_model.elements:
        ops.element('elasticBeamColumn',
                    el.id + 100,  # tag unik
                    el.n1, el.n2,
                    el.A, E_kNm2, el.I,
                    1)  # geomTransf — 2D tidak butuh transfor, tapi tetap

    # Beban UDL: elemsLoad
    # OpenSees: eleLoad -ele tag -type -beamUniform wy wx
    ops.timeSeries('Linear', 1)
    ops.pattern('Plain', 1, 1)
    for el in zs_model.elements:
        if el.w != 0:
            ops.eleLoad('-ele', el.id + 100, '-type', '-beamUniform', el.w, 0.0)

    ops.system('BandGeneral')
    ops.numberer('RCM')
    ops.constraints('Plain')
    ops.integrator('LoadControl', 1.0)
    ops.algorithm('Linear')
    ops.analysis('Static')
    ops.analyze(1)

    # --- Bandingkan displacement vertikal top kiri (node 4) ---
    u_zs = zs['u'][3*zs['node_idx'][4] + 1] * 1000  # mm
    u_ops = ops.nodeDisp(4, 2) * 1000  # mm
    print(f"\n  Δ vertikal top kiri:")
    print(f"    ZSTRUCT     = {u_zs:.4f} mm")
    print(f"    OpenSeesPy  = {u_ops:.4f} mm")
    assert_close(u_zs, u_ops, tol_pct=0.5, label="Δ vertikal top kiri")

    # Bandingkan displacement horizontal top kiri
    ux_zs = zs['u'][3*zs['node_idx'][4] + 0] * 1000
    ux_ops = ops.nodeDisp(4, 1) * 1000
    print(f"\n  Δ horizontal top kiri:")
    print(f"    ZSTRUCT     = {ux_zs:.6f} mm")
    print(f"    OpenSeesPy  = {ux_ops:.6f} mm")
    # Untuk simetris, nilai harus ~0; toleransi longgar
    assert_close(ux_zs, ux_ops, tol_pct=5.0, label="Δ horizontal top kiri")

    # Bandingkan rotasi
    th_zs = zs['u'][3*zs['node_idx'][4] + 2]
    th_ops = ops.nodeDisp(4, 3)
    print(f"\n  Rotasi top kiri:")
    print(f"    ZSTRUCT     = {th_zs:.6e} rad")
    print(f"    OpenSeesPy  = {th_ops:.6e} rad")
    assert_close(th_zs, th_ops, tol_pct=0.5, label="Rotasi top kiri")

    # Bandingkan reaksi vertikal
    R = zs['R']
    Ry_zs = R[3*zs['node_idx'][0]+1]
    Ry_ops = ops.nodeReaction(0, 2)
    print(f"\n  Reaksi vertikal node 0:")
    print(f"    ZSTRUCT     = {Ry_zs:.4f} kN")
    print(f"    OpenSeesPy  = {Ry_ops:.4f} kN")
    assert_close(Ry_zs, Ry_ops, tol_pct=0.5, label="Reaksi vertikal node 0")

    print("\n  ✓ BENCHMARK 5 PASSED — ZSTRUCT konsisten dengan OpenSeesPy\n")


if __name__ == '__main__':
    run()
