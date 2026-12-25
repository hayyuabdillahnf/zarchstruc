"""Combined axial + bending baja — SNI 1729:2020 Pasal H1."""
from dataclasses import dataclass, asdict
from .steel_axial import design_compression, CompressionInput
from .steel_flexure import design_flexure, FlexureInput


@dataclass
class CombinedInput:
    profile_name: str
    material_grade: str
    Pu_kN: float
    Mu_kNm: float
    K: float = 1.0
    L_mm: float = 3500.0
    Lb_mm: float = None


@dataclass
class CombinedResult:
    profile_name: str
    material_grade: str
    Pu_kN: float
    Mu_kNm: float
    phi_Pn_kN: float
    phi_Mn_kNm: float
    ratio_axial: float
    ratio_moment: float
    interaction_mode: str
    interaction_value: float
    interaction_limit: float
    status: str
    message: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def design_combined(inp: CombinedInput) -> CombinedResult:
    Lb = inp.Lb_mm if inp.Lb_mm else inp.L_mm

    comp = design_compression(CompressionInput(
        inp.profile_name, inp.material_grade,
        inp.Pu_kN, inp.K, inp.L_mm))
    flex = design_flexure(FlexureInput(
        inp.profile_name, inp.material_grade,
        inp.Mu_kNm, Lb))

    Pu, Mu = abs(inp.Pu_kN), abs(inp.Mu_kNm)
    phi_Pn, phi_Mn = comp.phi_Pn_kN, flex.phi_Mn_kNm

    ratio_a = Pu / phi_Pn if phi_Pn > 0 else float('inf')
    ratio_m = Mu / phi_Mn if phi_Mn > 0 else float('inf')

    if ratio_a >= 0.2:
        interaction = ratio_a + (8/9) * ratio_m
        mode = 'H1-1a'
    else:
        interaction = ratio_a / 2 + ratio_m
        mode = 'H1-1b'

    status = 'OK' if interaction <= 1.0 else 'NG'
    message = f"{'Aman' if status=='OK' else 'NG'} — {mode} ({interaction:.2f})"

    explanation = (
        f"KOMBINASI AKSIAL + BENDING:\n"
        f"Pu={Pu:.1f}, Mu={Mu:.1f}\n"
        f"φPn={phi_Pn:.1f}, φMn={phi_Mn:.1f}\n"
        f"Pu/φPn={ratio_a:.3f}, Mu/φMn={ratio_m:.3f}\n"
        f"Mode: {mode} → {interaction:.3f}\n"
        f"Status: {'AMAN' if status=='OK' else 'NG'}"
    )

    return CombinedResult(
        profile_name=inp.profile_name, material_grade=inp.material_grade,
        Pu_kN=Pu, Mu_kNm=Mu, phi_Pn_kN=phi_Pn, phi_Mn_kNm=phi_Mn,
        ratio_axial=ratio_a, ratio_moment=ratio_m,
        interaction_mode=mode, interaction_value=interaction,
        interaction_limit=1.0, status=status, message=message,
        explanation=explanation,
    )