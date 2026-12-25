"""Desain baja aksial — SNI 1729:2020."""
from dataclasses import dataclass, asdict
import math
from .steel_profiles import SteelProfile, get_material, PHI


@dataclass
class TensionInput:
    profile_name: str
    material_grade: str
    Pu_kN: float
    An_mm2: float = None
    U: float = 0.85


@dataclass
class TensionResult:
    profile_name: str
    material_grade: str
    Pu_kN: float
    fy_MPa: float
    fu_MPa: float
    Ag_mm2: float
    Pn_yield_kN: float
    phi_Pn_yield_kN: float
    An_mm2: float
    Pn_rupture_kN: float
    phi_Pn_rupture_kN: float
    phi_Pn_control_kN: float
    control_mode: str
    ratio: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_tension(inp: TensionInput) -> TensionResult:
    from .steel_profiles import get_profile
    prof = get_profile(inp.profile_name)
    mat = get_material(inp.material_grade)
    Fy, Fu, Ag = mat['fy'], mat['fu'], prof.A_mm2
    Pu = abs(inp.Pu_kN)

    Pn_yield = Fy * Ag / 1000.0
    phi_Pn_yield = PHI['tension_yield'] * Pn_yield

    An = inp.An_mm2 if inp.An_mm2 else 0.85 * Ag
    Ae = inp.U * An
    Pn_rupture = Fu * Ae / 1000.0
    phi_Pn_rupture = PHI['tension_rupture'] * Pn_rupture

    if phi_Pn_yield <= phi_Pn_rupture:
        phi_Pn_control = phi_Pn_yield
        control_mode = 'yield'
    else:
        phi_Pn_control = phi_Pn_rupture
        control_mode = 'rupture'

    ratio = Pu / phi_Pn_control if phi_Pn_control > 0 else float('inf')
    status = 'OK' if ratio <= 1.0 else 'NG'

    if status == 'OK':
        message = f"Aman — Pu={Pu:.1f} ≤ φPn={phi_Pn_control:.1f} kN ({ratio*100:.1f}%)"
    else:
        message = f"NG — Pu={Pu:.1f} > φPn={phi_Pn_control:.1f} kN ({ratio*100:.1f}%)"

    explanation = (
        f"BATANG TARIK:\n"
        f"1. Leleh: φPn = 0.90·Fy·Ag = {phi_Pn_yield:.1f} kN\n"
        f"2. Putus: φPn = 0.75·Fu·U·An = {phi_Pn_rupture:.1f} kN\n"
        f"Menentukan: {control_mode.upper()} ({phi_Pn_control:.1f} kN)\n"
        f"Pu = {Pu:.1f} → {'AMAN' if status=='OK' else 'NG'}"
    )

    return TensionResult(
        profile_name=inp.profile_name, material_grade=inp.material_grade,
        Pu_kN=Pu, fy_MPa=Fy, fu_MPa=Fu, Ag_mm2=Ag,
        Pn_yield_kN=Pn_yield, phi_Pn_yield_kN=phi_Pn_yield,
        An_mm2=An, Pn_rupture_kN=Pn_rupture, phi_Pn_rupture_kN=phi_Pn_rupture,
        phi_Pn_control_kN=phi_Pn_control, control_mode=control_mode,
        ratio=ratio, status=status, message=message, explanation=explanation,
    )


@dataclass
class CompressionInput:
    profile_name: str
    material_grade: str
    Pu_kN: float
    K: float = 1.0
    L_mm: float = 3500.0


@dataclass
class CompressionResult:
    profile_name: str
    material_grade: str
    Pu_kN: float
    fy_MPa: float
    Ag_mm2: float
    K: float
    L_mm: float
    r_min_mm: float
    KL_r: float
    Fe_MPa: float
    Fcr_MPa: float
    buckling_mode: str
    Pn_kN: float
    phi_Pn_kN: float
    ratio: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_compression(inp: CompressionInput) -> CompressionResult:
    from .steel_profiles import get_profile
    prof = get_profile(inp.profile_name)
    mat = get_material(inp.material_grade)
    Fy, E, Ag = mat['fy'], mat['E'], prof.A_mm2
    Pu = abs(inp.Pu_kN)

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
    ratio = Pu / phi_Pn if phi_Pn > 0 else float('inf')
    status = 'OK' if ratio <= 1.0 else 'NG'

    if status == 'OK':
        message = f"Aman — Pu={Pu:.1f} ≤ φPn={phi_Pn:.1f} kN (ratio {ratio*100:.1f}%, KL/r={KL_r:.1f})"
    else:
        message = f"NG — Pu={Pu:.1f} > φPn={phi_Pn:.1f} kN"

    explanation = (
        f"BATANG TEKAN:\n"
        f"KL/r = {KL_r:.1f} → mode {buckling_mode.upper()}\n"
        f"Fcr = {Fcr:.1f} MPa\n"
        f"φPn = 0.90·Fcr·Ag = {phi_Pn:.1f} kN\n"
        f"Pu = {Pu:.1f} → {'AMAN' if status=='OK' else 'NG'}"
    )

    return CompressionResult(
        profile_name=inp.profile_name, material_grade=inp.material_grade,
        Pu_kN=Pu, fy_MPa=Fy, Ag_mm2=Ag, K=inp.K, L_mm=inp.L_mm,
        r_min_mm=r_min, KL_r=KL_r, Fe_MPa=Fe, Fcr_MPa=Fcr,
        buckling_mode=buckling_mode, Pn_kN=Pn, phi_Pn_kN=phi_Pn,
        ratio=ratio, status=status, message=message, explanation=explanation,
    )


def find_lightest_profile_compression(Pu_kN, material_grade, K=1.0, L_mm=3500.0, profile_type='WF'):
    from .steel_profiles import list_profiles
    cands = list_profiles(profile_type)
    best = None
    best_result = None
    for name in cands:
        try:
            r = design_compression(CompressionInput(name, material_grade, Pu_kN, K, L_mm))
        except Exception:
            continue
        if r.status == 'OK':
            if best is None or r.Ag_mm2 < best.Ag_mm2:
                best = r
                best_result = (name, r)
    return best_result if best_result else (None, None)


def find_lightest_profile_tension(Pu_kN, material_grade, profile_type='WF'):
    from .steel_profiles import list_profiles
    cands = list_profiles(profile_type)
    best = None
    best_result = None
    for name in cands:
        try:
            r = design_tension(TensionInput(name, material_grade, Pu_kN))
        except Exception:
            continue
        if r.status == 'OK':
            if best is None or r.Ag_mm2 < best.Ag_mm2:
                best = r
                best_result = (name, r)
    return best_result if best_result else (None, None)