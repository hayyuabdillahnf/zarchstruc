"""Konstanta & helper SNI 2847:2019."""
import math

# ---------- Faktor reduksi φ (SNI 2847:2019 Tabel 21.2.2) ----------
PHI_FLEXURE_TENSION  = 0.90   # tension-controlled (εt >= 0.005)
PHI_FLEXURE_COMPRESS = 0.65   # compression-controlled (εt <= εty)
PHI_SHEAR            = 0.75
PHI_COMPRESSION      = 0.65   # kolom dengan spiral: 0.75

# Regangan beton ultimate
EPS_CU = 0.003


def beta1(fc_MPa: float) -> float:
    """Faktor β1 (SNI 2847:2019 pasal 22.2.2.4.3)."""
    if fc_MPa <= 28:
        return 0.85
    elif fc_MPa <= 55:
        return 0.85 - 0.05 * (fc_MPa - 28) / 7.0
    else:
        return 0.65


def phi_flexure(eps_t: float, fy_MPa: float) -> float:
    """Faktor reduksi φ untuk lentur berdasarkan εt (SNI 2847:2019 21.2.2).
    
    - εt >= 0.005           → φ = 0.90 (tension-controlled)
    - εt <= εty             → φ = 0.65 (compression-controlled)
    - di antara             → interpolasi linier
    """
    ety = fy_MPa / 200000.0  # εy = fy/Es, Es = 200000 MPa
    if eps_t >= 0.005:
        return PHI_FLEXURE_TENSION
    if eps_t <= ety:
        return PHI_FLEXURE_COMPRESS
    # interpolasi linier antara (ety, 0.65) dan (0.005, 0.90)
    frac = (eps_t - ety) / (0.005 - ety)
    return PHI_FLEXURE_COMPRESS + frac * (PHI_FLEXURE_TENSION - PHI_FLEXURE_COMPRESS)


def rho_min_beam(fc_MPa: float, fy_MPa: float) -> float:
    """ρmin balok (SNI 2847:2019 pasal 9.6.1.2)."""
    return max(0.25 * math.sqrt(fc_MPa) / fy_MPa, 1.4 / fy_MPa)


def rho_max_tension_controlled(fc_MPa: float, fy_MPa: float) -> float:
    """ρmax untuk penampang tension-controlled (εt = 0.005).
    Turunan dari keseimbangan regangan.
    """
    b1 = beta1(fc_MPa)
    # c/d = 0.003 / (0.003 + 0.005) = 0.375
    c_over_d = EPS_CU / (EPS_CU + 0.005)
    # a = β1·c
    # As·fy = 0.85·f'c·b·a → ρ = As/(b·d) = 0.85·f'c·β1·(c/d)/fy
    return 0.85 * fc_MPa * b1 * c_over_d / fy_MPa


# ---------- Kontrol jarak & selimut ----------
def min_clear_spacing(d_bar_mm: float, d_agg_mm: float = 20.0) -> float:
    """Jarak bersih minimum antar tulangan (SNI 2847:2019 pasal 25.2.1)."""
    return max(25.0, d_bar_mm, 4.0/3.0 * d_agg_mm)


def effective_depth(h_mm: float, cover_mm: float, d_stirrup_mm: float,
                    d_main_mm: float) -> float:
    """d = h - cover - d_stirrup - d_main/2."""
    return h_mm - cover_mm - d_stirrup_mm - d_main_mm / 2.0
