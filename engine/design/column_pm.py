"""Desain kolom SNI 2847:2019 — interaksi P-M."""
import numpy as np
from dataclasses import dataclass, asdict
from .sni_2847 import beta1, phi_flexure, EPS_CU
from .rebar import bar_area

Es_MPa = 200000.0


@dataclass
class ColumnInput:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    n_bars_total: int
    d_bar_mm: float
    cover_mm: float = 40.0
    d_tie_mm: float = 10.0
    tie_type: str = 'tied'
    Pu_kN: float = 0.0
    Mu_kNm: float = 0.0


@dataclass
class ColumnResult:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Pu_kN: float
    Mu_kNm: float
    d_eff_mm: float
    n_bars_top: int
    n_bars_bot: int
    As_total_mm2: float
    rho_total: float
    rho_min: float
    rho_max: float
    Ag_mm2: float
    P0_kN: float
    phiPn_max_kN: float
    phiMn_capacity_kNm: float
    balanced_phiPn_kN: float
    balanced_phiMn_kNm: float
    peak_phiMn_kNm: float
    peak_phiMn_at_phiPn_kN: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def _compute_pn_mn(c, b, h, fc, fy, d_c, d_t, As_c, As_t):
    b1 = beta1(fc)
    a = min(b1 * c, h)
    Cc = 0.85 * fc * b * a

    eps_c = EPS_CU * (c - d_c) / c
    fs_c = eps_c * Es_MPa if abs(eps_c) * Es_MPa < fy else np.sign(eps_c) * fy
    Fs_c = fs_c * As_c

    eps_t = EPS_CU * (c - d_t) / c
    fs_t = eps_t * Es_MPa if abs(eps_t) * Es_MPa < fy else np.sign(eps_t) * fy
    Fs_t = fs_t * As_t

    Pn = Cc + Fs_c + Fs_t
    Mn = Cc * (h / 2 - a / 2) + Fs_c * (h / 2 - d_c) + Fs_t * (h / 2 - d_t)
    eps_t_bar = EPS_CU * (d_t - c) / c
    return Pn, Mn, eps_t_bar


def generate_pm_curve(inp: ColumnInput, n_points=200):
    b, h, fc, fy = inp.b_mm, inp.h_mm, inp.fc_MPa, inp.fy_MPa
    d_eff = inp.cover_mm + inp.d_tie_mm + inp.d_bar_mm / 2.0
    d_c = d_eff
    d_t = h - d_eff

    n_per_face = inp.n_bars_total // 2
    As_face = n_per_face * bar_area(inp.d_bar_mm)
    As_c = As_t = As_face
    Ag = b * h
    Ast = As_c + As_t

    P0 = 0.85 * fc * (Ag - Ast) + fy * Ast
    phi_Pn_max = 0.80 * 0.65 * P0 if inp.tie_type == 'tied' else 0.85 * 0.75 * P0

    c_values = np.concatenate([
        np.linspace(0.05 * h, 0.5 * h, 60),
        np.linspace(0.5 * h, 1.5 * h, 100),
        np.linspace(1.5 * h, 5 * h, 30),
        np.array([10 * h, 50 * h, 500 * h])
    ])

    phiPn_list, phiMn_list = [], []
    for c in c_values:
        Pn, Mn, eps_t = _compute_pn_mn(c, b, h, fc, fy, d_c, d_t, As_c, As_t)
        phi = phi_flexure(eps_t, fy)
        phiPn = phi * Pn / 1000.0
        phiMn = phi * Mn / 1e6
        if phiPn > phi_Pn_max / 1000.0:
            phiPn = phi_Pn_max / 1000.0
        phiPn_list.append(phiPn)
        phiMn_list.append(phiMn)

    return np.array(phiPn_list), np.array(phiMn_list)


def _capacity_at_pu(phiPn_arr, phiMn_arr, Pu):
    order = np.argsort(phiPn_arr)
    x_s = phiPn_arr[order]
    y_s = phiMn_arr[order]
    env_x, env_y = [], []
    for x, y in zip(x_s, y_s):
        if env_x and abs(x - env_x[-1]) < 5.0:
            env_y[-1] = max(env_y[-1], y)
        else:
            env_x.append(x)
            env_y.append(y)
    env_x, env_y = np.array(env_x), np.array(env_y)
    if Pu < env_x[0] or Pu > env_x[-1]:
        return 0.0
    for i in range(len(env_x) - 1):
        if env_x[i] <= Pu <= env_x[i+1]:
            if env_x[i+1] == env_x[i]:
                return max(env_y[i], env_y[i+1])
            t = (Pu - env_x[i]) / (env_x[i+1] - env_x[i])
            return env_y[i] + t * (env_y[i+1] - env_y[i])
    return 0.0


def design_column(inp: ColumnInput) -> ColumnResult:
    b, h, fc, fy = inp.b_mm, inp.h_mm, inp.fc_MPa, inp.fy_MPa
    Ag = b * h
    d_eff = inp.cover_mm + inp.d_tie_mm + inp.d_bar_mm / 2.0
    n_per_face = inp.n_bars_total // 2
    As_total = inp.n_bars_total * bar_area(inp.d_bar_mm)
    rho = As_total / Ag
    rho_min, rho_max = 0.01, 0.08

    P0 = 0.85 * fc * (Ag - As_total) + fy * As_total
    phi_Pn_max = 0.80 * 0.65 * P0 if inp.tie_type == 'tied' else 0.85 * 0.75 * P0

    phiPn_arr, phiMn_arr = generate_pm_curve(inp, 200)

    d_t = h - d_eff
    Pn_bal, Mn_bal, _ = _compute_pn_mn(
        d_t, b, h, fc, fy, d_eff, d_t, As_total / 2, As_total / 2)
    phi_bal = phi_flexure(0.0, fy)
    bal_Pn = phi_bal * Pn_bal / 1000.0
    bal_Mn = phi_bal * Mn_bal / 1e6

    peak_idx = int(np.argmax(phiMn_arr))
    peak_Mn = float(phiMn_arr[peak_idx])
    peak_Pn = float(phiPn_arr[peak_idx])

    phiMn_cap = _capacity_at_pu(phiPn_arr, phiMn_arr, inp.Pu_kN)

    if rho < rho_min:
        status = 'NG'
        message = f"ρ={rho:.4f} < ρmin={rho_min:.4f}"
    elif rho > rho_max:
        status = 'NG'
        message = f"ρ={rho:.4f} > ρmax={rho_max:.4f}"
    elif inp.Pu_kN > phi_Pn_max / 1000.0:
        status = 'NG'
        message = f"Pu={inp.Pu_kN:.1f} > φPn_max={phi_Pn_max/1000:.1f}"
    elif abs(inp.Mu_kNm) <= phiMn_cap:
        status = 'OK'
        message = f"Mu={inp.Mu_kNm:.1f} ≤ φMn={phiMn_cap:.1f}"
    else:
        status = 'NG'
        message = f"Mu={inp.Mu_kNm:.1f} > φMn={phiMn_cap:.1f}"

    return ColumnResult(
        b, h, fc, fy, inp.Pu_kN, inp.Mu_kNm, d_eff,
        n_per_face, n_per_face, As_total, rho,
        rho_min, rho_max, Ag,
        P0/1000, phi_Pn_max/1000, phiMn_cap,
        bal_Pn, bal_Mn, peak_Mn, peak_Pn,
        status, message,
    )