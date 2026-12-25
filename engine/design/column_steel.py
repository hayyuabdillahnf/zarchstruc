"""Desain kolom baja — SNI 1729:2020 (tekan + momen)."""
from dataclasses import dataclass, asdict
import math


@dataclass
class SteelColumnInput:
    profile_name: str
    material_grade: str
    Pu_kN: float
    Mu_kNm: float = 0.0
    K: float = 1.0
    L_mm: float = 4000.0


@dataclass
class SteelColumnResult:
    profile_name: str
    material_grade: str
    Pu_kN: float
    Mu_kNm: float
    K: float
    L_mm: float
    fy_MPa: float
    Ag_mm2: float
    KL_r: float
    Fe_MPa: float
    Fcr_MPa: float
    buckling_mode: str
    phi_Pn_kN: float
    phi_Mn_kNm: float
    ratio_axial: float
    ratio_moment: float
    interaction: float
    interaction_mode: str
    slenderness_ok: bool
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_steel_column(inp: SteelColumnInput) -> SteelColumnResult:
    from .steel_profiles import get_profile, get_material, PHI
    from .steel_profiles_ext import ALL_EXTRA_PROFILES

    try:
        prof = get_profile(inp.profile_name)
    except KeyError:
        prof = ALL_EXTRA_PROFILES[inp.profile_name]

    mat = get_material(inp.material_grade)
    Fy, E, Ag = mat['fy'], mat['E'], prof.A_mm2
    Pu, Mu = abs(inp.Pu_kN), abs(inp.Mu_kNm)

    r_min = min(prof.rx_mm, prof.ry_mm)
    KL_r = (inp.K * inp.L_mm) / r_min
    Fe = (math.pi ** 2 * E) / (KL_r ** 2)
    KL_r_limit = 4.71 * math.sqrt(E / Fy)

    if KL_r <= KL_r_limit:
        Fcr = (0.658 ** (Fy / Fe)) * Fy
        buckling_mode = 'inelastic'
    else:
        Fcr = 0.877 * Fe
        buckling_mode = 'elastic'

    Pn = Fcr * Ag / 1000.0
    phi_Pn = PHI['compression'] * Pn

    Zx = prof.Zx_mm3
    Mp = Fy * Zx / 1e6
    phi_Mn = PHI['flexure'] * Mp

    slenderness_ok = KL_r <= 200.0
    ratio_a = Pu / phi_Pn if phi_Pn > 0 else float('inf')
    ratio_m = Mu / phi_Mn if phi_Mn > 0 else 0.0

    if ratio_a >= 0.2:
        interaction = ratio_a + (8/9) * ratio_m
        mode = 'H1-1a'
    else:
        interaction = ratio_a / 2 + ratio_m
        mode = 'H1-1b'

    status = 'OK' if (interaction <= 1.0 and slenderness_ok) else 'NG'

    if status == 'OK':
        message = (f"Aman — {mode} ({interaction:.2f}), "
                   f"KL/r={KL_r:.1f}")
    else:
        msg_list = []
        if interaction > 1.0:
            msg_list.append(f"interaksi {interaction:.2f}")
        if not slenderness_ok:
            msg_list.append(f"KL/r={KL_r:.1f} > 200")
        message = "NG — " + ", ".join(msg_list)

    explanation = (
        f"KOLOM BAJA {prof.name}:\n"
        f"Pu = {Pu:.1f} kN, Mu = {Mu:.1f} kN·m\n"
        f"KL/r = {KL_r:.1f} ({'OK' if slenderness_ok else 'TERLALU LANGSING'})\n"
        f"Fcr = {Fcr:.1f} MPa ({buckling_mode})\n"
        f"φPn = {phi_Pn:.1f} kN, φMn = {phi_Mn:.1f} kN·m\n"
        f"Interaksi {mode} = {interaction:.2f}\n"
        f"Status: {'AMAN' if status=='OK' else 'NG'}"
    )

    return SteelColumnResult(
        inp.profile_name, inp.material_grade, Pu, Mu,
        inp.K, inp.L_mm, Fy, Ag, KL_r, Fe, Fcr, buckling_mode,
        phi_Pn, phi_Mn, ratio_a, ratio_m, interaction, mode,
        slenderness_ok, status, message, explanation,
    )