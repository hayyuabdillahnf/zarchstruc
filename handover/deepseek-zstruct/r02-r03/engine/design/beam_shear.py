"""Desain geser balok SNI 2847:2019."""
import math
from dataclasses import dataclass, asdict
from .rebar import bar_area


@dataclass
class ShearInput:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Vu_kN: float
    d_mm: float
    d_stirrup_mm: float = 10.0
    n_legs: int = 2       # sengkang 2 kaki


@dataclass
class ShearResult:
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Vu_kN: float
    d_mm: float

    # Kapasitas beton
    Vc_kN: float
    phiVc_kN: float

    # Kapasitas baja
    Vs_required_kN: float
    Av_mm2: float
    Av_s_required_mm2_per_mm: float
    s_required_mm: float
    s_max_mm: float
    s_used_mm: float
    Vs_provided_kN: float

    # Total
    phiVn_kN: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def design_beam_shear(inp: ShearInput) -> ShearResult:
    """Desain tulangan geser balok SNI 2847:2019.
    
    Vc = 0.17·λ·√f'c·b·d  (SNI 2847:2019 pasal 22.5.5.1)
    Vs = Av·fy·d/s
    φ = 0.75
    """
    b = inp.b_mm
    h = inp.h_mm
    fc = inp.fc_MPa
    fy = inp.fy_MPa
    d = inp.d_mm
    Vu = abs(inp.Vu_kN)
    phi = 0.75
    lam = 1.0  # beton normal

    # Vc (N)
    Vc = 0.17 * lam * math.sqrt(fc) * b * d / 1000.0  # kN
    phiVc = phi * Vc

    # Cek apakah perlu tulangan geser
    if Vu <= phiVc / 2:
        # tidak perlu tulangan geser (tapi tetap pasang minimum)
        pass

    # Vs required
    Vs_req = max(0.0, (Vu / phi) - Vc)

    # Batas Vs maks (SNI 2847:2019 22.5.1.2)
    Vs_max = 0.66 * math.sqrt(fc) * b * d / 1000.0  # kN

    if Vs_req > Vs_max:
        return ShearResult(
            b_mm=b, h_mm=h, fc_MPa=fc, fy_MPa=fy,
            Vu_kN=Vu, d_mm=d,
            Vc_kN=Vc, phiVc_kN=phiVc,
            Vs_required_kN=Vs_req,
            Av_mm2=0.0, Av_s_required_mm2_per_mm=0.0,
            s_required_mm=0.0, s_max_mm=0.0, s_used_mm=0.0,
            Vs_provided_kN=0.0, phiVn_kN=0.0,
            status='NG',
            message=f"Vs_req ({Vs_req:.1f}) > Vs_max ({Vs_max:.1f}) — "
                    "perbesar penampang"
        )

    # Av (2 kaki sengkang)
    Av = inp.n_legs * bar_area(inp.d_stirrup_mm)

    # s required
    if Vs_req > 0:
        s_req = Av * fy * d / (Vs_req * 1000.0)  # mm
    else:
        s_req = 1e9  # tidak butuh

    # s_max (SNI 2847:2019 9.7.6.2.2)
    # Kalau Vs <= 0.33√f'c·b·d → s_max = d/2 atau 600mm
    # Kalau Vs > 0.33√f'c·b·d → s_max = d/4 atau 300mm
    Vs_threshold = 0.33 * math.sqrt(fc) * b * d / 1000.0
    if Vs_req <= Vs_threshold:
        s_max = min(d / 2, 600.0)
    else:
        s_max = min(d / 4, 300.0)

    # s_used = min(s_req, s_max), dibulatkan ke bawah ke 25mm
    s_used = min(s_req, s_max)
    s_used = math.floor(s_used / 25.0) * 25.0
    s_used = max(s_used, 50.0)  # minimum praktis

    # Vs provided
    Vs_prov = Av * fy * d / s_used / 1000.0  # kN
    phiVn = phi * (Vc + Vs_prov)

    status = 'OK' if phiVn >= Vu else 'NG'
    message = 'OK' if status == 'OK' else f"φVn ({phiVn:.1f}) < Vu ({Vu:.1f})"

    return ShearResult(
        b_mm=b, h_mm=h, fc_MPa=fc, fy_MPa=fy,
        Vu_kN=Vu, d_mm=d,
        Vc_kN=Vc, phiVc_kN=phiVc,
        Vs_required_kN=Vs_req,
        Av_mm2=Av,
        Av_s_required_mm2_per_mm=Av / s_used,
        s_required_mm=s_req,
        s_max_mm=s_max,
        s_used_mm=s_used,
        Vs_provided_kN=Vs_prov,
        phiVn_kN=phiVn,
        status=status, message=message,
    )
