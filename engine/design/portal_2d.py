"""Analisis Portal 2D — Direct Stiffness Method (2D frame)."""
import numpy as np
from dataclasses import dataclass, asdict
from typing import List


@dataclass
class PortalNode:
    id: int
    x: float
    y: float
    fix_x: bool = False
    fix_y: bool = False
    fix_r: bool = False


@dataclass
class PortalElement:
    id: int
    n1: int
    n2: int
    E_kPa: float
    A_m2: float
    I_m4: float
    w_kN_per_m: float = 0.0


@dataclass
class PortalResult:
    n_nodes: int
    n_elements: int
    max_M_kNm: float
    max_V_kN: float
    max_N_kN: float
    max_disp_mm: float
    reactions: dict
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def solve_portal_2d(nodes, elements, nodal_loads=None):
    nodal_loads = nodal_loads or {}
    node_idx = {n.id: i for i, n in enumerate(nodes)}
    n_dof = len(nodes) * 3
    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)

    for el in elements:
        n1 = nodes[node_idx[el.n1]]
        n2 = nodes[node_idx[el.n2]]
        dx, dy = n2.x - n1.x, n2.y - n1.y
        L = np.hypot(dx, dy)
        c, s = dx / L, dy / L

        E, A, I = el.E_kPa, el.A_m2, el.I_m4
        EA_L = E * A / L
        EI_L3 = E * I / L**3
        EI_L2 = E * I / L**2
        EI_L = E * I / L

        k_local = np.array([
            [EA_L, 0, 0, -EA_L, 0, 0],
            [0, 12*EI_L3, 6*EI_L2, 0, -12*EI_L3, 6*EI_L2],
            [0, 6*EI_L2, 4*EI_L, 0, -6*EI_L2, 2*EI_L],
            [-EA_L, 0, 0, EA_L, 0, 0],
            [0, -12*EI_L3, -6*EI_L2, 0, 12*EI_L3, -6*EI_L2],
            [0, 6*EI_L2, 2*EI_L, 0, -6*EI_L2, 4*EI_L],
        ])

        T = np.array([
            [c, s, 0, 0, 0, 0],
            [-s, c, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0],
            [0, 0, 0, c, s, 0],
            [0, 0, 0, -s, c, 0],
            [0, 0, 0, 0, 0, 1],
        ])

        k_global = T.T @ k_local @ T
        dofs = [
            3*node_idx[el.n1], 3*node_idx[el.n1]+1, 3*node_idx[el.n1]+2,
            3*node_idx[el.n2], 3*node_idx[el.n2]+1, 3*node_idx[el.n2]+2,
        ]
        K[np.ix_(dofs, dofs)] += k_global

        w = el.w_kN_per_m
        if w != 0:
            fef_local = np.array([0, w*L/2, w*L**2/12, 0, w*L/2, -w*L**2/12])
            F[dofs] += T.T @ fef_local

    for nid, (Fx, Fy, Mz) in nodal_loads.items():
        i = node_idx[nid]
        F[3*i] += Fx
        F[3*i+1] += Fy
        F[3*i+2] += Mz

    restrained = np.zeros(n_dof, dtype=bool)
    for n in nodes:
        i = node_idx[n.id]
        if n.fix_x: restrained[3*i] = True
        if n.fix_y: restrained[3*i+1] = True
        if n.fix_r: restrained[3*i+2] = True

    free_idx = np.where(~restrained)[0]
    if len(free_idx) == 0:
        raise ValueError("Semua DOF terkunci — tidak ada yang bisa dihitung")

    try:
        u_free = np.linalg.solve(
            K[np.ix_(free_idx, free_idx)], F[free_idx])
    except np.linalg.LinAlgError:
        raise ValueError("Struktur tidak stabil (singular)")

    u = np.zeros(n_dof)
    u[free_idx] = u_free
    R = K @ u - F

    max_M = max_V = max_N = 0.0
    for el in elements:
        n1 = nodes[node_idx[el.n1]]
        n2 = nodes[node_idx[el.n2]]
        dx, dy = n2.x - n1.x, n2.y - n1.y
        L = np.hypot(dx, dy)
        c, s = dx / L, dy / L
        dofs = [
            3*node_idx[el.n1], 3*node_idx[el.n1]+1, 3*node_idx[el.n1]+2,
            3*node_idx[el.n2], 3*node_idx[el.n2]+1, 3*node_idx[el.n2]+2,
        ]
        u_global = u[dofs]
        T = np.array([
            [c, s, 0, 0, 0, 0],
            [-s, c, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0],
            [0, 0, 0, c, s, 0],
            [0, 0, 0, -s, c, 0],
            [0, 0, 0, 0, 0, 1],
        ])
        u_local = T @ u_global

        E, A, I = el.E_kPa, el.A_m2, el.I_m4
        EA_L = E * A / L
        EI_L3 = E * I / L**3
        EI_L2 = E * I / L**2
        EI_L = E * I / L
        k_local = np.array([
            [EA_L, 0, 0, -EA_L, 0, 0],
            [0, 12*EI_L3, 6*EI_L2, 0, -12*EI_L3, 6*EI_L2],
            [0, 6*EI_L2, 4*EI_L, 0, -6*EI_L2, 2*EI_L],
            [-EA_L, 0, 0, EA_L, 0, 0],
            [0, -12*EI_L3, -6*EI_L2, 0, 12*EI_L3, -6*EI_L2],
            [0, 6*EI_L2, 2*EI_L, 0, -6*EI_L2, 4*EI_L],
        ])
        f_local = k_local @ u_local
        if el.w_kN_per_m != 0:
            w = el.w_kN_per_m
            f_local -= np.array([0, w*L/2, w*L**2/12, 0, w*L/2, -w*L**2/12])
        max_M = max(max_M, abs(f_local[2]), abs(f_local[5]))
        max_V = max(max_V, abs(f_local[1]), abs(f_local[4]))
        max_N = max(max_N, abs(f_local[0]), abs(f_local[3]))

    max_disp = max(np.hypot(u[3*i], u[3*i+1]) * 1000
                   for i in range(len(nodes)))

    reactions = {}
    for n in nodes:
        i = node_idx[n.id]
        if n.fix_x or n.fix_y or n.fix_r:
            reactions[n.id] = {
                'Rx_kN': round(float(R[3*i]), 2),
                'Ry_kN': round(float(R[3*i+1]), 2),
                'Mz_kNm': round(float(R[3*i+2]), 2),
            }

    return PortalResult(
        len(nodes), len(elements),
        round(max_M, 2), round(max_V, 2), round(max_N, 2),
        round(max_disp, 2), reactions, 'OK',
        f'Analisis selesai: {len(nodes)} node, {len(elements)} elemen'
    )


def build_simple_portal(n_bays, n_floors, bay_width_m, floor_height_m,
                        beam_profile, col_profile, material_grade,
                        load_gravity_kN_per_m):
    from .steel_profiles import get_profile, get_material
    from .steel_profiles_ext import ALL_EXTRA_PROFILES
    try:
        bp = get_profile(beam_profile)
    except KeyError:
        bp = ALL_EXTRA_PROFILES[beam_profile]
    try:
        cp = get_profile(col_profile)
    except KeyError:
        cp = ALL_EXTRA_PROFILES[col_profile]
    mat = get_material(material_grade)
    E = mat['E'] * 1000.0

    nodes = []
    nid = 0
    node_at = {}
    for f in range(n_floors + 1):
        for b in range(n_bays + 1):
            x = b * bay_width_m
            y = f * floor_height_m
            is_base = (f == 0)
            nodes.append(PortalNode(nid, x, y,
                                    fix_x=is_base, fix_y=is_base, fix_r=is_base))
            node_at[(f, b)] = nid
            nid += 1

    elements = []
    eid = 0
    for f in range(1, n_floors + 1):
        for b in range(n_bays):
            elements.append(PortalElement(
                eid, node_at[(f, b)], node_at[(f, b+1)],
                E, bp.A_mm2/1e6, bp.Ix_mm4/1e12,
                w_kN_per_m=load_gravity_kN_per_m))
            eid += 1
    for f in range(n_floors):
        for b in range(n_bays + 1):
            elements.append(PortalElement(
                eid, node_at[(f, b)], node_at[(f+1, b)],
                E, cp.A_mm2/1e6, cp.Ix_mm4/1e12,
                w_kN_per_m=0.0))
            eid += 1

    return nodes, elements