"""Konstanta & helper SNI 2847:2019."""
import math

PHI_FLEXURE_TENSION = 0.90
PHI_FLEXURE_COMPRESS = 0.65
PHI_SHEAR = 0.75
PHI_COMPRESSION = 0.65
EPS_CU = 0.003


def beta1(fc_MPa):
    if fc_MPa <= 28:
        return 0.85
    elif fc_MPa <= 55:
        return 0.85 - 0.05 * (fc_MPa - 28) / 7.0
    else:
        return 0.65


def phi_flexure(eps_t, fy_MPa):
    ety = fy_MPa / 200000.0
    if eps_t >= 0.005:
        return PHI_FLEXURE_TENSION
    if eps_t <= ety:
        return PHI_FLEXURE_COMPRESS
    frac = (eps_t - ety) / (0.005 - ety)
    return PHI_FLEXURE_COMPRESS + frac * (PHI_FLEXURE_TENSION - PHI_FLEXURE_COMPRESS)


def rho_min_beam(fc_MPa, fy_MPa):
    return max(0.25 * math.sqrt(fc_MPa) / fy_MPa, 1.4 / fy_MPa)


def rho_max_tension_controlled(fc_MPa, fy_MPa):
    b1 = beta1(fc_MPa)
    c_over_d = EPS_CU / (EPS_CU + 0.005)
    return 0.85 * fc_MPa * b1 * c_over_d / fy_MPa


def min_clear_spacing(d_bar_mm, d_agg_mm=20.0):
    return max(25.0, d_bar_mm, 4.0/3.0 * d_agg_mm)


def effective_depth(h_mm, cover_mm, d_stirrup_mm, d_main_mm):
    return h_mm - cover_mm - d_stirrup_mm - d_main_mm / 2.0