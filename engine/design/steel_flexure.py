"""Balok lentur baja — SNI 1729:2020 Pasal F & G."""
from dataclasses import dataclass, asdict
import math
from .steel_profiles import get_material, PHI


@dataclass
class FlexureInput:
    profile_name: str
    material_grade: str
    Mu_kNm: float
    Lb_mm: float
    Cb: float = 1.0
    rts_mm: float = None
    J_mm4: float = None
    ho_mm: float = None
    # Optional fields appended for backward compatible callers.
    span_mm: float = None
    w_service_kN_per_m: float = None


@dataclass
class FlexureResult:
    profile_name: str
    material_grade: str
    Mu_kNm: float
    Lb_mm: float
    fy_MPa: float
    Zx_mm3: float
    Sx_mm3: float
    Mp_kNm: float
    Mr_kNm: float
    Lp_mm: float
    Lr_mm: float
    ltb_mode: str
    Mn_ltb_kNm: float
    Mn_kNm: float
    phi_Mn_kNm: float
    Vu_kN: float
    Aw_mm2: float
    Vn_kN: float
    phi_Vn_kN: float
    w_service_kN_per_m: float
    delta_mm: float
    L_over_delta: float
    delta_limit_mm: float
    delta_ok: bool
    ratio_moment: float
    ratio_shear: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_flexure(inp: FlexureInput) -> FlexureResult:
    from .steel_profiles import get_profile
    from .steel_profiles_ext import ALL_EXTRA_PROFILES
    try:
        prof = get_profile(inp.profile_name)
    except KeyError:
        if inp.profile_name in ALL_EXTRA_PROFILES:
            prof = ALL_EXTRA_PROFILES[inp.profile_name]
        else:
            raise

    mat = get_material(inp.material_grade)
    Fy, E = mat['fy'], mat['E']
    Mu = abs(inp.Mu_kNm)
    Lb = inp.Lb_mm
    span = inp.span_mm if inp.span_mm is not None else Lb
    if not all(math.isfinite(v) and v > 0 for v in (span, Lb, inp.Cb)):
        raise ValueError("Bentang, panjang tanpa bracing dan Cb harus positif")
    if Lb > span:
        raise ValueError("Panjang tanpa bracing melebihi bentang")
    if not math.isfinite(Mu):
        raise ValueError("Mu harus finite")

    Zx, Sx = prof.Zx_mm3, prof.Sx_mm3
    ry, bf, tf = prof.ry_mm, prof.b_mm, prof.tf_mm
    d, tw = prof.h_mm, prof.tw_mm

    Mp = Fy * Zx / 1e6
    Lp = 1.76 * ry * math.sqrt(E / Fy)
    Mr = 0.7 * Fy * Sx / 1e6

    rts = inp.rts_mm if inp.rts_mm else 0.7 * ry
    J = inp.J_mm4 if inp.J_mm4 else (bf * tf**3 / 3 + d * tw**3 / 3)
    ho = inp.ho_mm if inp.ho_mm else (d - tf)

    ratio_sx_ho = J / (Sx * ho) if (Sx * ho) > 0 else 0
    inner = ratio_sx_ho + math.sqrt(ratio_sx_ho**2 + 6.76 * (0.7 * Fy / E)**2)
    Lr = 1.95 * rts * (E / (0.7 * Fy)) * math.sqrt(inner)

    if Lb <= Lp:
        Mn = Mp
        ltb_mode = 'yield'
    elif Lb <= Lr:
        Mn = Mp - (Mp - Mr) * (Lb - Lp) / (Lr - Lp)
        ltb_mode = 'inelastic'
    else:
        Lb_rts = Lb / rts
        Fcr = (inp.Cb * math.pi**2 * E / (Lb_rts**2) *
               math.sqrt(1 + 0.078 * ratio_sx_ho * (Lb_rts**2)))
        Mn = Fcr * Sx / 1e6
        ltb_mode = 'elastic'

    phi_Mn = PHI['flexure'] * Mn

    Aw = d * tw
    h_tw = (d - 2 * tf) / tw if tw > 0 else 0
    h_tw_limit = 2.24 * math.sqrt(E / Fy)
    Cv = 1.0 if h_tw <= h_tw_limit else 0.9
    Vn = 0.6 * Fy * Aw * Cv / 1000.0
    phi_Vn = PHI['shear'] * Vn

    # Simply supported beam with uniform load. Lb affects LTB only.
    L_m = span / 1000.0
    Vu = 4 * Mu / L_m  # wL/2 when Mu=wL²/8
    # Legacy callers without service load use the ultimate UDL as an explicit
    # conservative illustrative estimate (not a verified load combination).
    w_service = inp.w_service_kN_per_m if inp.w_service_kN_per_m is not None else 8 * Mu / L_m**2
    if not math.isfinite(w_service) or w_service < 0:
        raise ValueError("Beban layan harus finite dan non-negatif")
    Ix = prof.Ix_mm4
    delta = 5 * w_service * span**4 / (384 * E * Ix)
    L_over_delta = span / delta if delta > 0 else float('inf')
    delta_limit = span / 240.0
    delta_ok = delta <= delta_limit

    ratio_moment = Mu / phi_Mn if phi_Mn > 0 else float('inf')
    ratio_shear = Vu / phi_Vn if phi_Vn > 0 else float('inf')
    all_ok = (ratio_moment <= 1.0 and ratio_shear <= 1.0 and delta_ok)
    status = 'OK' if all_ok else 'NG'

    if status == 'OK':
        message = f"Aman — Mu={Mu:.1f} ≤ φMn={phi_Mn:.1f} ({ratio_moment*100:.1f}%), δ={delta:.1f}mm (L/{L_over_delta:.0f})"
    else:
        parts = []
        if ratio_moment > 1.0: parts.append(f"Momen {ratio_moment*100:.0f}%")
        if ratio_shear > 1.0: parts.append(f"Geser")
        if not delta_ok: parts.append(f"Defleksi L/{L_over_delta:.0f}")
        message = "NG — " + ", ".join(parts)

    explanation = (
        f"BALOK LENTUR BAJA:\n"
        f"Mp = Fy·Zx = {Mp:.1f} kN·m\n"
        f"Lp = {Lp:.0f} mm, Lr = {Lr:.0f} mm, Lb = {Lb:.0f} mm\n"
        f"Mode LTB: {ltb_mode.upper()}\n"
        f"L={span:.0f} mm; Vu={Vu:.1f} kN; w layan={w_service:.2f} kN/m\n"
        + ("Asumsi lama: L=Lb bila L tidak diberikan; beban layan=UDL ult bila tidak diberikan.\n"
           if inp.span_mm is None or inp.w_service_kN_per_m is None else "")
        +
        f"φMn = {phi_Mn:.1f} kN·m, φVn = {phi_Vn:.1f} kN\n"
        f"δ = {delta:.1f} mm (L/{L_over_delta:.0f}), batas L/240\n"
        f"Status: {'AMAN' if status=='OK' else 'NG'}"
    )

    return FlexureResult(
        profile_name=inp.profile_name, material_grade=inp.material_grade,
        Mu_kNm=Mu, Lb_mm=Lb, fy_MPa=Fy, Zx_mm3=Zx, Sx_mm3=Sx,
        Mp_kNm=Mp, Mr_kNm=Mr, Lp_mm=Lp, Lr_mm=Lr, ltb_mode=ltb_mode,
        Mn_ltb_kNm=Mn, Mn_kNm=Mn, phi_Mn_kNm=phi_Mn,
        Vu_kN=Vu, Aw_mm2=Aw, Vn_kN=Vn, phi_Vn_kN=phi_Vn,
        w_service_kN_per_m=w_service, delta_mm=delta,
        L_over_delta=L_over_delta, delta_limit_mm=delta_limit,
        delta_ok=delta_ok, ratio_moment=ratio_moment,
        ratio_shear=ratio_shear, status=status, message=message,
        explanation=explanation,
    )


def find_lightest_beam_flexure(Mu_kNm, material_grade, Lb_mm, profile_group='WF', *, span_mm=None, w_service_kN_per_m=None, Cb=1.0):
    from .steel_profiles import WF_PROFILES
    from .steel_profiles_ext import WF_LARGE
    if profile_group == 'WF':
        candidates = {**WF_PROFILES, **WF_LARGE}
    else:
        candidates = WF_PROFILES
    best = None
    best_result = None
    for name in candidates:
        try:
            r = design_flexure(FlexureInput(name, material_grade, Mu_kNm, Lb_mm, Cb=Cb, span_mm=span_mm, w_service_kN_per_m=w_service_kN_per_m))
        except Exception:
            continue
        if r.status == 'OK':
            from .steel_profiles import get_profile
            from .steel_profiles_ext import ALL_EXTRA_PROFILES
            try:
                prof = get_profile(name)
            except KeyError:
                prof = ALL_EXTRA_PROFILES[name]
            if best is None or prof.A_mm2 < best.A_mm2:
                best = prof
                best_result = (name, r)
    return best_result if best_result else (None, None)