"""Benchmark 5: cross-check ZSTRUCT vs OpenSeesPy."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.model import Node, Element, Support, FrameModel
from engine.solver import solve
from engine.validation import assert_close


def run():
    print("=" * 72)
    print("BENCHMARK 5 — ZSTRUCT vs OpenSeesPy")
    print("=" * 72)

    try:
        import openseespy.opensees as ops
    except ImportError:
        print("  [SKIP] OpenSeesPy tidak terinstal — pip install openseespy")
        print("  (benchmark lain tetap jalan tanpa ini)\n")
        return

    # Kasus: portal 1 bentang 2 lantai, jepit, UDL di balok
    L, H = 6.0, 3.5
    E = 23500e6
    Ab, Ib = 0.30*0.50, 0.30*0.50**3/12
    Ac, Ic = 0.40*0.40, 0.40*0.40**3/12
    w = -12.0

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
        ops.node(n.id, float(n.x), float(n.y))

    ops.fix(0, 1, 1, 1)
    ops.fix(1, 1, 1, 1)

    ops.geomTransf('Linear', 1)

    for el in zs_model.elements:
        ops.element('elasticBeamColumn',
                    el.id + 100,
                    el.n1, el.n2,
                    float(el.A), float(E), float(el.I),
                    1)

    ops.timeSeries('Linear', 1)
    ops.pattern('Plain', 1, 1)
    for el in zs_model.elements:
        if el.w != 0:
            # OpenSees eleLoad -beamUniform wy wx
            # wy = beban ke arah lokal y (positif = ke atas)
            ops.eleLoad('-ele', el.id + 100,
                        '-type', '-beamUniform', float(el.w), 0.0)

    ops.system('BandGeneral')
    ops.numberer('RCM')
    ops.constraints('Plain')
    ops.integrator('LoadControl', 1.0)
    ops.algorithm('Linear')
    ops.analysis('Static')
    ops.analyze(1)

    # --- Bandingkan displacement vertikal top kiri (node 4) ---
    u_zs = zs['u'][3*zs['node_idx'][4] + 1] * 1000  # mm
    u_ops = ops.nodeDisp(4, 2) * 1000
    print(f"\n  Δ vertikal top kiri:")
    print(f"    ZSTRUCT     = {u_zs:14.6f} mm")
    print(f"    OpenSeesPy  = {u_ops:14.6f} mm")
    assert_close(u_zs, u_ops, 0.5, "Δ vertikal top kiri")

    # --- Rotasi top kiri ---
    th_zs = zs['u'][3*zs['node_idx'][4] + 2]
    th_ops = ops.nodeDisp(4, 3)
    print(f"\n  Rotasi top kiri:")
    print(f"    ZSTRUCT     = {th_zs:14.6e} rad")
    print(f"    OpenSeesPy  = {th_ops:14.6e} rad")
    assert_close(th_zs, th_ops, 0.5, "Rotasi top kiri")

    # --- Reaksi vertikal node 0 ---
    Ry_zs = zs['R'][3*zs['node_idx'][0] + 1]
    Ry_ops = ops.nodeReaction(0, 2)
    print(f"\n  Reaksi vertikal node 0:")
    print(f"    ZSTRUCT     = {Ry_zs:14.6f} kN")
    print(f"    OpenSeesPy  = {Ry_ops:14.6f} kN")
    assert_close(Ry_zs, Ry_ops, 0.5, "Reaksi vertikal node 0")

    # --- Momen ujung balok lantai 1 (elemen 4, node 2) ---
    M_zs = zs_model.elements[4]._f_local[2]
    # OpenSees: eleForce(eleTag) → [Fx1, Fy1, M1, Fx2, Fy2, M2] lokal
    M_ops = ops.eleForce(4 + 100)[2]
    print(f"\n  Momen ujung balok lantai 1 @node 2:")
    print(f"    ZSTRUCT     = {M_zs:14.6f} kN·m")
    print(f"    OpenSeesPy  = {M_ops:14.6f} kN·m")
    assert_close(M_zs, M_ops, 1.0, "M ujung balok @node 2")

    print("\n  ✓ BENCHMARK 5 PASSED — ZSTRUCT konsisten dengan OpenSeesPy\n")
