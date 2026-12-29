"""ZSTRUCT R0.2 — Direct Stiffness Method solver (2D frame)."""
import numpy as np
from .model import FrameModel


def element_stiffness_local(E, A, I, L):
    EA_L = E * A / L
    EI_L3 = E * I / L**3
    EI_L2 = E * I / L**2
    EI_L = E * I / L
    return np.array([
        [ EA_L,      0,        0,  -EA_L,      0,        0],
        [    0,  12*EI_L3, 6*EI_L2,     0, -12*EI_L3, 6*EI_L2],
        [    0,  6*EI_L2, 4*EI_L,      0, -6*EI_L2, 2*EI_L],
        [-EA_L,      0,        0,   EA_L,      0,        0],
        [    0, -12*EI_L3,-6*EI_L2,    0,  12*EI_L3,-6*EI_L2],
        [    0,  6*EI_L2, 2*EI_L,      0, -6*EI_L2, 4*EI_L],
    ], dtype=float)


def transformation_matrix(c, s):
    return np.array([
        [ c,  s, 0,  0,  0, 0],
        [-s,  c, 0,  0,  0, 0],
        [ 0,  0, 1,  0,  0, 0],
        [ 0,  0, 0,  c,  s, 0],
        [ 0,  0, 0, -s,  c, 0],
        [ 0,  0, 0,  0,  0, 1],
    ], dtype=float)


def fixed_end_forces_udl(w, L):
    """Fixed-end force lokal untuk UDL w arah lokal y.
    Konvensi f = [N1, V1, M1, N2, V2, M2].
    """
    return np.array([0, w*L/2, w*L*L/12, 0, w*L/2, -w*L*L/12], dtype=float)


def solve(model: FrameModel):
    model.validate()

    n_nodes = len(model.nodes)
    n_dof = n_nodes * 3
    node_idx = {n.id: i for i, n in enumerate(model.nodes)}

    K = np.zeros((n_dof, n_dof))
    F = np.zeros(n_dof)

    # ---- Assembly ----
    for el in model.elements:
        n1 = model.node_by_id(el.n1)
        n2 = model.node_by_id(el.n2)
        dx, dy = n2.x - n1.x, n2.y - n1.y
        L = float(np.hypot(dx, dy))
        c, s = dx / L, dy / L

        k_loc = element_stiffness_local(el.E, el.A, el.I, L)
        T = transformation_matrix(c, s)
        k_glob = T.T @ k_loc @ T

        dof = [
            3*node_idx[el.n1]+0, 3*node_idx[el.n1]+1, 3*node_idx[el.n1]+2,
            3*node_idx[el.n2]+0, 3*node_idx[el.n2]+1, 3*node_idx[el.n2]+2,
        ]
        K[np.ix_(dof, dof)] += k_glob

        fef_local = fixed_end_forces_udl(el.w, L)
        F[dof] += T.T @ fef_local

        el._L = L
        el._dof = dof
        el._T = T
        el._k_loc = k_loc
        el._fef_local = fef_local

    # ---- Beban titik nodal ----
    for nid, (Fx, Fy, Mz) in model._nodal_loads.items():
        i = node_idx[nid]
        F[3*i + 0] += Fx
        F[3*i + 1] += Fy
        F[3*i + 2] += Mz

    F_orig = F.copy()

    # ---- Boundary conditions ----
    restrained = np.zeros(n_dof, dtype=bool)
    for sup in model.supports:
        idx = node_idx[sup.node]
        if sup.type == 'fixed':
            restrained[3*idx:3*idx+3] = True
        elif sup.type == 'pin':
            restrained[3*idx:3*idx+2] = True
        elif sup.type == 'roller':
            restrained[3*idx+1] = True
        else:
            raise ValueError(f"Tipe tumpuan tidak dikenal: {sup.type}")

    free_idx = np.where(~restrained)[0]

    Kff = K[np.ix_(free_idx, free_idx)]
    Ff = F[free_idx]

    # ---- Solve ----
    try:
        uf = np.linalg.solve(Kff, Ff)
    except np.linalg.LinAlgError as e:
        raise ValueError(f"Sistem singular — model tidak stabil: {e}")

    u = np.zeros(n_dof)
    u[free_idx] = uf

    # ---- Reactions ----
    R = K @ u - F_orig

    # ---- Element end forces (local) ----
    for el in model.elements:
        u_glob = u[el._dof]
        u_loc = el._T @ u_glob
        f_loc = el._k_loc @ u_loc - el._fef_local
        el._f_local = f_loc
        el._u_local = u_loc

    # ---- Summary ----
    summary = _compute_summary(model, u, node_idx)

    return {
        'u': u,
        'R': R,
        'node_idx': node_idx,
        'free_idx': free_idx,
        'summary': summary,
        'model': model,
    }


def _compute_summary(model, u, node_idx):
    maxM = maxV = maxN = maxD = 0.0
    for el in model.elements:
        f = el._f_local
        N = max(abs(f[0]), abs(f[3]))
        V = max(abs(f[1]), abs(f[4]))
        M = max(abs(f[2]), abs(f[5]))
        if el.type == 'beam':
            maxM = max(maxM, M)
            maxV = max(maxV, V)
        if el.type == 'col':
            maxN = max(maxN, N)
    for n in model.nodes:
        idx = node_idx[n.id]
        d = float(np.hypot(u[3*idx], u[3*idx+1]))
        maxD = max(maxD, d)
    return {
        'maxM_kNm': float(maxM),
        'maxV_kN': float(maxV),
        'maxN_kN': float(maxN),
        'maxD_mm': float(maxD * 1000),
    }
