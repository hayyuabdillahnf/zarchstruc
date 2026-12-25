"""Truss baja bentang lebar — SNI 1729:2020."""
import numpy as np
from dataclasses import dataclass, asdict


@dataclass
class TrussGeometry:
    nodes: list
    elements: list
    supports: list
    L_mm: float
    H_mm: float
    n_panels: int
    truss_type: str


def _all_profiles():
    from .steel_profiles import WF_PROFILES, H_PROFILES
    from .steel_profiles_ext import ALL_EXTRA_PROFILES
    return {**WF_PROFILES, **H_PROFILES, **ALL_EXTRA_PROFILES}


def _get_profile_any(name):
    all_p = _all_profiles()
    if name not in all_p:
        raise KeyError(f"Profil '{name}' tidak ada")
    return all_p[name]


def _list_profiles_by_type(profile_type):
    all_p = _all_profiles()
    return [k for k, v in all_p.items() if v.profile_type == profile_type]


def _common_grid(L_mm, H_mm, n_panels):
    Lp = L_mm / n_panels
    nodes = []
    for i in range(n_panels + 1):
        nodes.append({'id': i, 'x': i * Lp, 'y': H_mm})
    for i in range(n_panels + 1):
        nodes.append({'id': n_panels + 1 + i, 'x': i * Lp, 'y': 0})
    return nodes, Lp


def generate_pratt(L_mm, H_mm, n_panels):
    nodes, Lp = _common_grid(L_mm, H_mm, n_panels)
    top = lambda i: i
    bot = lambda i: n_panels + 1 + i
    elements = []
    eid = 0
    for i in range(n_panels):
        elements.append({'id': eid, 'n1': top(i), 'n2': top(i+1), 'type': 'top_chord', 'L': Lp}); eid += 1
    for i in range(n_panels):
        elements.append({'id': eid, 'n1': bot(i), 'n2': bot(i+1), 'type': 'bottom_chord', 'L': Lp}); eid += 1
    for i in range(n_panels + 1):
        elements.append({'id': eid, 'n1': bot(i), 'n2': top(i), 'type': 'vertical', 'L': H_mm}); eid += 1
    Ld = np.hypot(Lp, H_mm)
    half = n_panels // 2
    for i in range(half):
        elements.append({'id': eid, 'n1': bot(i), 'n2': top(i+1), 'type': 'diagonal', 'L': Ld}); eid += 1
    for i in range(half, n_panels):
        elements.append({'id': eid, 'n1': bot(i+1), 'n2': top(i), 'type': 'diagonal', 'L': Ld}); eid += 1
    supports = [
        {'node': bot(0), 'fix_x': True, 'fix_y': True},
        {'node': bot(n_panels), 'fix_x': False, 'fix_y': True},
    ]
    return TrussGeometry(nodes, elements, supports, L_mm, H_mm, n_panels, 'pratt')


def generate_howe(L_mm, H_mm, n_panels):
    nodes, Lp = _common_grid(L_mm, H_mm, n_panels)
    top = lambda i: i
    bot = lambda i: n_panels + 1 + i
    elements = []
    eid = 0
    for i in range(n_panels):
        elements.append({'id': eid, 'n1': top(i), 'n2': top(i+1), 'type': 'top_chord', 'L': Lp}); eid += 1
    for i in range(n_panels):
        elements.append({'id': eid, 'n1': bot(i), 'n2': bot(i+1), 'type': 'bottom_chord', 'L': Lp}); eid += 1
    for i in range(n_panels + 1):
        elements.append({'id': eid, 'n1': bot(i), 'n2': top(i), 'type': 'vertical', 'L': H_mm}); eid += 1
    Ld = np.hypot(Lp, H_mm)
    half = n_panels // 2
    for i in range(half):
        elements.append({'id': eid, 'n1': top(i), 'n2': bot(i+1), 'type': 'diagonal', 'L': Ld}); eid += 1
    for i in range(half, n_panels):
        elements.append({'id': eid, 'n1': top(i+1), 'n2': bot(i), 'type': 'diagonal', 'L': Ld}); eid += 1
    supports = [
        {'node': bot(0), 'fix_x': True, 'fix_y': True},
        {'node': bot(n_panels), 'fix_x': False, 'fix_y': True},
    ]
    return TrussGeometry(nodes, elements, supports, L_mm, H_mm, n_panels, 'howe')


def generate_warren(L_mm, H_mm, n_panels):
    Lp = L_mm / n_panels
    hp = Lp / 2
    nodes = []
    for i in range(n_panels + 1):
        nodes.append({'id': i, 'x': i * Lp, 'y': 0})
    for i in range(1, n_panels + 1):
        nodes.append({'id': n_panels + i, 'x': (i - 0.5) * Lp, 'y': H_mm})
    bot = lambda i: i
    top = lambda i: n_panels + i
    elements = []
    eid = 0
    for i in range(1, n_panels):
        elements.append({'id': eid, 'n1': top(i), 'n2': top(i+1), 'type': 'top_chord', 'L': Lp}); eid += 1
    for i in range(n_panels):
        elements.append({'id': eid, 'n1': bot(i), 'n2': bot(i+1), 'type': 'bottom_chord', 'L': Lp}); eid += 1
    Ld = np.hypot(hp, H_mm)
    for i in range(1, n_panels + 1):
        elements.append({'id': eid, 'n1': bot(i-1), 'n2': top(i), 'type': 'diagonal', 'L': Ld}); eid += 1
        elements.append({'id': eid, 'n1': bot(i), 'n2': top(i), 'type': 'diagonal', 'L': Ld}); eid += 1
    supports = [
        {'node': bot(0), 'fix_x': True, 'fix_y': True},
        {'node': bot(n_panels), 'fix_x': False, 'fix_y': True},
    ]
    return TrussGeometry(nodes, elements, supports, L_mm, H_mm, n_panels, 'warren')


def generate_truss(truss_type, L_mm, H_mm, n_panels):
    if truss_type == 'pratt':
        return generate_pratt(L_mm, H_mm, n_panels)
    if truss_type == 'howe':
        return generate_howe(L_mm, H_mm, n_panels)
    if truss_type == 'warren':
        return generate_warren(L_mm, H_mm, n_panels)
    raise ValueError(f"Truss type '{truss_type}' tidak dikenal")


def distribute_load_top_chord(geom, w_kN_per_m):
    n = geom.n_panels
    Lp_m = (geom.L_mm / n) / 1000.0
    loads = []
    if geom.truss_type == 'warren':
        for i in range(1, n + 1):
            loads.append((n + i, 0.0, -w_kN_per_m * Lp_m))
    else:
        for i in range(n + 1):
            Fy = -w_kN_per_m * Lp_m / 2 if (i == 0 or i == n) else -w_kN_per_m * Lp_m
            loads.append((i, 0.0, Fy))
    return loads


def solve_truss_2d(geom, E_MPa, A_mm2, nodal_loads):
    nodes = geom.nodes
    elements = geom.elements
    supports = geom.supports
    idx = {n['id']: i for i, n in enumerate(nodes)}
    n_nodes = len(nodes)
    n_dof = n_nodes * 2
    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)
    for el in elements:
        i1, i2 = idx[el['n1']], idx[el['n2']]
        n1, n2 = nodes[i1], nodes[i2]
        dx, dy = n2['x'] - n1['x'], n2['y'] - n1['y']
        L = np.hypot(dx, dy)
        c, s = dx / L, dy / L
        k = (E_MPa * A_mm2 / L) * np.array([
            [c*c, c*s, -c*c, -c*s],
            [c*s, s*s, -c*s, -s*s],
            [-c*c, -c*s, c*c, c*s],
            [-c*s, -s*s, c*s, s*s],
        ])
        dofs = [2*i1, 2*i1+1, 2*i2, 2*i2+1]
        K[np.ix_(dofs, dofs)] += k
    for nid, Fx, Fy in nodal_loads:
        i = idx[nid]
        F[2*i] += Fx * 1000
        F[2*i+1] += Fy * 1000
    restrained = np.zeros(n_dof, dtype=bool)
    for sup in supports:
        i = idx[sup['node']]
        if sup['fix_x']: restrained[2*i] = True
        if sup['fix_y']: restrained[2*i+1] = True
    free = np.where(~restrained)[0]
    try:
        u_free = np.linalg.solve(K[np.ix_(free, free)], F[free])
    except np.linalg.LinAlgError:
        raise ValueError("Truss tidak stabil")
    u = np.zeros(n_dof)
    u[free] = u_free
    forces = []
    for el in elements:
        i1, i2 = idx[el['n1']], idx[el['n2']]
        n1, n2 = nodes[i1], nodes[i2]
        dx, dy = n2['x'] - n1['x'], n2['y'] - n1['y']
        L = np.hypot(dx, dy)
        c, s = dx / L, dy / L
        d_ax = c*(u[2*i2] - u[2*i1]) + s*(u[2*i2+1] - u[2*i1+1])
        forces.append((E_MPa * A_mm2 / L) * d_ax / 1000.0)
    return u, forces


@dataclass
class TrussInput:
    L_m: float
    H_m: float
    n_panels: int
    truss_type: str
    material_grade: str
    w_load_kN_per_m: float
    profile_type: str = 'SHS'


@dataclass
class TrussResult:
    L_m: float
    H_m: float
    n_panels: int
    truss_type: str
    n_nodes: int
    n_elements: int
    max_tension_kN: float
    max_compression_kN: float
    max_deflection_mm: float
    L_over_delta: float
    delta_ok: bool
    profile_tension: str
    profile_compression: str
    final_profile: str
    total_steel_kg: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def _find_lightest_tension(Pu, mat, ptype):
    from .steel_axial import design_tension, TensionInput
    cands = sorted(_list_profiles_by_type(ptype),
                   key=lambda n: _get_profile_any(n).A_mm2)
    for name in cands:
        try:
            res = design_tension(TensionInput(name, mat, Pu))
            if res.status == 'OK':
                return name, res
        except Exception:
            continue
    return None, None


def _find_lightest_compression(Pu, mat, L_mm, ptype):
    from .steel_axial import design_compression, CompressionInput
    cands = sorted(_list_profiles_by_type(ptype),
                   key=lambda n: _get_profile_any(n).A_mm2)
    for name in cands:
        try:
            res = design_compression(CompressionInput(name, mat, Pu, 1.0, L_mm))
            if res.status == 'OK':
                return name, res
        except Exception:
            continue
    return None, None


def design_truss(inp: TrussInput) -> TrussResult:
    geom = generate_truss(inp.truss_type, inp.L_m * 1000,
                          inp.H_m * 1000, inp.n_panels)
    loads = distribute_load_top_chord(geom, inp.w_load_kN_per_m)

    E = 200000
    u1, f1 = solve_truss_2d(geom, E, 2000.0, loads)

    max_ten = max(f1) if f1 else 0.0
    max_comp = abs(min(f1)) if f1 else 0.0
    max_L = max(el['L'] for el in geom.elements)

    prof_ten = prof_comp = None
    if max_ten > 0:
        prof_ten, _ = _find_lightest_tension(max_ten, inp.material_grade, inp.profile_type)
    if max_comp > 0:
        prof_comp, _ = _find_lightest_compression(
            max_comp, inp.material_grade, max_L, inp.profile_type)

    if prof_ten and prof_comp:
        A_t = _get_profile_any(prof_ten).A_mm2
        A_c = _get_profile_any(prof_comp).A_mm2
        final = prof_ten if A_t >= A_c else prof_comp
    elif prof_ten:
        final = prof_ten
    elif prof_comp:
        final = prof_comp
    else:
        return TrussResult(
            inp.L_m, inp.H_m, inp.n_panels, inp.truss_type,
            len(geom.nodes), len(geom.elements),
            max_ten, max_comp, 0, 0, False,
            '-', '-', '-', 0, 'NG',
            'Tidak ada profil yang memenuhi',
            'Perbesar profil atau perpendek bentang')

    A_design = _get_profile_any(final).A_mm2
    u2, f2 = solve_truss_2d(geom, E, A_design, loads)

    max_disp = max(np.hypot(u2[2*i], u2[2*i+1])
                   for i in range(len(geom.nodes)))
    delta_mm = max_disp
    L_mm = inp.L_m * 1000
    L_over_delta = L_mm / delta_mm if delta_mm > 0 else float('inf')
    delta_limit = L_mm / 300.0
    delta_ok = delta_mm <= delta_limit

    total_steel = sum(A_design * 1e-6 * (el['L'] / 1000) * 7850
                      for el in geom.elements)

    all_ok = delta_ok
    status = 'OK' if all_ok else 'NG'
    if all_ok:
        message = (f"Aman — ten={max_ten:.1f}, comp={max_comp:.1f} kN, "
                   f"δ={delta_mm:.1f}mm (L/{L_over_delta:.0f}), "
                   f"profil={final}")
    else:
        message = (f"NG — δ={delta_mm:.1f}mm (L/{L_over_delta:.0f}), "
                   f"batas L/300={delta_limit:.1f}mm")

    explanation = (
        f"TRUSS BAJA BENTANG LEBAR — {inp.truss_type.upper()}\n"
        f"  L={inp.L_m}m, H={inp.H_m}m, {inp.n_panels} panel\n"
        f"  Material: {inp.material_grade}, Beban: {inp.w_load_kN_per_m} kN/m\n"
        f"\n"
        f"ANALISIS:\n"
        f"  Max tension    = {max_ten:.1f} kN\n"
        f"  Max compression = {max_comp:.1f} kN\n"
        f"\n"
        f"DESAIN:\n"
        f"  Profil tension     : {prof_ten or '-'}\n"
        f"  Profil compression : {prof_comp or '-'}\n"
        f"  Profil terpilih    : {final} (A={A_design:.0f} mm²)\n"
        f"\n"
        f"DEFLEKSI:\n"
        f"  δ = {delta_mm:.1f} mm (L/{L_over_delta:.0f})\n"
        f"  Batas L/300 = {delta_limit:.1f} mm\n"
        f"  Status: {'OK' if delta_ok else 'NG'}\n"
        f"\n"
        f"TOTAL STEEL: {total_steel:.0f} kg\n"
        f"\n"
        f"CATATAN ARSITEK:\n"
        f"  - Bentang lebar = defleksi KRITIS, bukan kekuatan\n"
        f"  - Kalau defleksi NG: perbesar profil ATAU perbesar H\n"
        f"  - Pratt: diagonal tarik, efisien gravitasi (default)\n"
        f"  - Howe: diagonal tekan, kurang efisien tapi estetis\n"
        f"  - Warren: zigzag, paling estetis untuk arsitektur"
    )

    return TrussResult(
        inp.L_m, inp.H_m, inp.n_panels, inp.truss_type,
        len(geom.nodes), len(geom.elements),
        max_ten, max_comp, delta_mm, L_over_delta, delta_ok,
        prof_ten or '-', prof_comp or '-', final,
        total_steel, status, message, explanation,
    )