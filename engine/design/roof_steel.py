"""Kuda-kuda atap baja ringan (bentang 6–18 m)."""
from dataclasses import dataclass, asdict
import math


@dataclass
class RoofInput:
    span_m: float
    slope_deg: float
    load_kN_per_m: float
    material_grade: str = 'BJ37'
    truss_type: str = 'howe'


@dataclass
class RoofResult:
    span_m: float
    slope_deg: float
    height_m: float
    n_panels: int
    truss_type: str
    max_tension_kN: float
    max_compression_kN: float
    max_deflection_mm: float
    L_over_delta: float
    profile_bottom_chord: str
    profile_top_chord: str
    profile_web: str
    total_steel_kg: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_roof_truss(inp: RoofInput) -> RoofResult:
    from .steel_truss import design_truss, TrussInput

    slope_rad = math.radians(inp.slope_deg)
    height = inp.span_m * math.tan(slope_rad) / 2

    n_panels = max(4, int(inp.span_m / 2.0))
    if n_panels % 2 == 1:
        n_panels += 1

    truss_res = design_truss(TrussInput(
        L_m=inp.span_m, H_m=max(height, 1.5),
        n_panels=n_panels, truss_type=inp.truss_type,
        material_grade=inp.material_grade,
        w_load_kN_per_m=inp.load_kN_per_m,
        profile_type='SHS',
    ))

    explanation = (
        f"KUDA-KUDA ATAP BAJA RINGAN:\n"
        f"Bentang = {inp.span_m} m, Kemiringan = {inp.slope_deg}°\n"
        f"Tinggi puncak ≈ {height:.2f} m\n"
        f"Tipe = {inp.truss_type.upper()}, {n_panels} panel\n"
        f"Profil = {truss_res.final_profile}\n"
        f"Tarik maks = {truss_res.max_tension_kN:.1f} kN\n"
        f"Tekan maks = {truss_res.max_compression_kN:.1f} kN\n"
        f"Defleksi = {truss_res.max_deflection_mm:.1f} mm "
        f"(L/{truss_res.L_over_delta:.0f})\n"
        f"Total baja ≈ {truss_res.total_steel_kg:.0f} kg"
    )

    return RoofResult(
        inp.span_m, inp.slope_deg, height, n_panels, inp.truss_type,
        truss_res.max_tension_kN, truss_res.max_compression_kN,
        truss_res.max_deflection_mm, truss_res.L_over_delta,
        truss_res.final_profile, truss_res.final_profile,
        truss_res.final_profile, truss_res.total_steel_kg,
        truss_res.status, truss_res.message, explanation,
    )