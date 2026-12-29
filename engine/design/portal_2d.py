"""Analisis Portal 2D — Direct Stiffness Method (2D frame)."""
import numpy as np
from dataclasses import dataclass, asdict, field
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
    w_kN_per_m: float = 0.0  # local +y
    wx_kN_per_m: float = 0.0  # local +x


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
    member_results: dict = field(default_factory=dict)
    node_displacements: dict = field(default_factory=dict)
    reactions_raw: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


def solve_portal_2d(nodes, elements, nodal_loads=None):
    """Linear elastic 2D frame, units kN/m/kPa.

    Member w and wx are signed in local +y and +x respectively; w (gravity on left-to-right horizontal
    members is negative). No releases, second-order, or nonlinear effects.
    """
    nodes, elements = list(nodes), list(elements)
    nodal_loads = {} if nodal_loads is None else nodal_loads
    if not nodes or not elements:
        raise ValueError("Model harus memiliki node dan elemen")
    node_idx = {n.id: i for i, n in enumerate(nodes)}
    if len(node_idx) != len(nodes) or len({e.id for e in elements}) != len(elements):
        raise ValueError("ID node/elemen duplikat")
    if any(not np.all(np.isfinite([n.x, n.y])) for n in nodes):
        raise ValueError("Koordinat node tidak valid")
    if any(not isinstance(v, (bool, np.bool_)) for n in nodes for v in (n.fix_x, n.fix_y, n.fix_r)):
        raise ValueError("Tumpuan harus boolean")
    connected = set()
    n_dof = len(nodes) * 3
    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)
    records = []
    for el in elements:
        if el.n1 not in node_idx or el.n2 not in node_idx or el.n1 == el.n2:
            raise ValueError("Konektivitas elemen tidak valid")
        n1, n2 = nodes[node_idx[el.n1]], nodes[node_idx[el.n2]]
        dx, dy = n2.x-n1.x, n2.y-n1.y
        L = float(np.hypot(dx, dy))
        E, A, I, w, wx = el.E_kPa, el.A_m2, el.I_m4, el.w_kN_per_m, el.wx_kN_per_m
        if not np.all(np.isfinite([L,E,A,I,w,wx])) or min(L,E,A,I) <= 0:
            raise ValueError("Panjang/E/A/I harus positif dan semua nilai finite")
        connected.update((el.n1, el.n2))
        c, t = dx/L, dy/L
        ea, a, b, d = E*A/L, E*I/L**3, E*I/L**2, E*I/L
        k = np.array([
            [ea,0,0,-ea,0,0],
            [0,12*a,6*b,0,-12*a,6*b],
            [0,6*b,4*d,0,-6*b,2*d],
            [-ea,0,0,ea,0,0],
            [0,-12*a,-6*b,0,12*a,-6*b],
            [0,6*b,2*d,0,-6*b,4*d],
        ])
        T = np.array([[c,t,0,0,0,0],[-t,c,0,0,0,0],[0,0,1,0,0,0],
                      [0,0,0,c,t,0],[0,0,0,-t,c,0],[0,0,0,0,0,1]])
        dof = [3*node_idx[n]+j for n in (el.n1,el.n2) for j in range(3)]
        q = np.array([wx*L/2,w*L/2,w*L**2/12,wx*L/2,w*L/2,-w*L**2/12])
        K[np.ix_(dof,dof)] += T.T @ k @ T
        F[dof] += T.T @ q
        records.append((el,L,k,T,q,dof))
    if connected != set(node_idx):
        raise ValueError("Node tanpa elemen")
    for nid, load in nodal_loads.items():
        if nid not in node_idx or np.shape(load) != (3,) or not np.all(np.isfinite(load)):
            raise ValueError("Beban nodal tidak valid")
        i = node_idx[nid]*3
        F[i:i+3] += load

    restrained = np.array([v for n in nodes for v in (n.fix_x,n.fix_y,n.fix_r)], dtype=bool)
    free = np.flatnonzero(~restrained)
    u = np.zeros(n_dof)
    if not np.all(np.isfinite(K)) or not np.all(np.isfinite(F)):
        raise ValueError("Matriks/beban tidak finite")
    if len(free):
        Kff = K[np.ix_(free,free)]
        diag = np.diag(Kff)
        if np.any(diag <= 0):
            raise ValueError("Struktur tidak stabil")
        # Diagonal scaling avoids comparing translation and rotation units directly.
        scale = np.sqrt(diag)
        Ks = Kff / scale[:,None] / scale[None,:]
        if np.linalg.matrix_rank(Ks, tol=1e-10) < len(free):
            raise ValueError("Struktur singular atau sangat ill-conditioned")
        try:
            u[free] = np.linalg.solve(Ks,F[free]/scale)/scale
        except np.linalg.LinAlgError as exc:
            raise ValueError("Struktur tidak stabil") from exc
    R = K@u-F
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(R)):
        raise ValueError("Hasil tidak finite")
    if len(free) and np.max(np.abs(R[free])) > 1e-7 * max(1., np.max(np.abs(F)), np.max(np.abs(K@u))):
        raise ValueError("Residual keseimbangan melampaui toleransi")

    max_M = max_V = max_N = max_disp = 0.
    member_results = {}
    poly = np.polynomial.polynomial
    def real_stations(coeff):
        return [float(z.real) for z in poly.polyroots(coeff)
                if abs(z.imag) < 1e-8 and 0 < z.real < 1]
    for el,L,k,T,q,dof in records:
        ul = T @ u[dof]
        f = k @ ul - q
        w = el.w_kN_per_m
        # Section sign convention M(0)=-f[2], V(0)=f[1].
        x = [0.,L]
        if w != 0 and 0 < -f[1]/w < L:
            x.append(-f[1]/w)
        moments = [-f[2]+f[1]*xi+w*xi**2/2 for xi in x]
        shears = [f[1], f[1]+w*L]
        axial = [-f[0], -f[0]-el.wx_kN_per_m*L]  # tension positive
        max_M = max(max_M, *(abs(m) for m in moments))
        max_V = max(max_V, *(abs(v) for v in shears))
        max_N = max(max_N, *(abs(n) for n in axial))
        # Exact prismatic member displacements in normalized coordinate r=x/L:
        # cubic Hermite interpolation plus quartic particular UDL solution.
        u1,v1,r1,u2,v2,r2 = ul
        ax = el.wx_kN_per_m*L**2/(2*el.E_kPa*el.A_m2)
        a = np.array([u1,u2-u1+ax,-ax])
        b = np.array([v1,L*r1,-3*v1-2*L*r1+3*v2-L*r2,
                      2*v1+L*r1-2*v2+L*r2,0.])
        b += w*L**4/(24*el.E_kPa*el.I_m4)*np.array([0,0,1,-2,1])
        norm2 = poly.polyadd(poly.polymul(a,a),poly.polymul(b,b))
        stations = [0.,1.] + real_stations(poly.polyder(norm2))
        member_disp = max(float(np.hypot(poly.polyval(r,a),poly.polyval(r,b)))*1000 for r in stations)
        max_disp = max(max_disp, member_disp)
        member_results[el.id] = {'M_min_kNm':float(min(moments)), 'M_max_kNm':float(max(moments)),
            'V_min_kN':float(min(shears)), 'V_max_kN':float(max(shears)),
            'N_min_kN':float(min(axial)), 'N_max_kN':float(max(axial)),
            'max_disp_mm':member_disp, 'end_forces_local':[float(v) for v in f]}

    reactions = {}
    reactions_raw = {}
    node_displacements = {}
    for n in nodes:
        i = 3*node_idx[n.id]
        node_displacements[n.id] = dict(zip(('ux_m','uy_m','rz_rad'),[float(v) for v in u[i:i+3]]))
        if n.fix_x or n.fix_y or n.fix_r:
            reactions_raw[n.id] = dict(zip(('Rx_kN','Ry_kN','Mz_kNm'),[float(v) for v in R[i:i+3]]))
            reactions[n.id] = dict(zip(('Rx_kN','Ry_kN','Mz_kNm'), [round(float(v),2) for v in R[i:i+3]]))
    return PortalResult(len(nodes),len(elements),round(max_M,2),round(max_V,2),
                        round(max_N,2),round(max_disp,2),reactions,'OK',
                        f'Analisis elastis 2D selesai: {len(nodes)} node, {len(elements)} elemen',
                        member_results, node_displacements, reactions_raw)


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

    if not isinstance(n_bays, (int, np.integer)) or not isinstance(n_floors, (int, np.integer)) or min(n_bays, n_floors) < 1:
        raise ValueError('Jumlah bentang/lantai harus bilangan bulat positif')
    if not np.all(np.isfinite([bay_width_m, floor_height_m, load_gravity_kN_per_m])) or min(bay_width_m, floor_height_m) <= 0 or load_gravity_kN_per_m < 0:
        raise ValueError('Geometri/beban gravitasi tidak valid')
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
                w_kN_per_m=-load_gravity_kN_per_m))
            eid += 1
    for f in range(n_floors):
        for b in range(n_bays + 1):
            elements.append(PortalElement(
                eid, node_at[(f, b)], node_at[(f+1, b)],
                E, cp.A_mm2/1e6, cp.Ix_mm4/1e12,
                w_kN_per_m=0.0))
            eid += 1

    return nodes, elements