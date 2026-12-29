"""Desain lentur balok SNI 2847:2019."""
import math
from dataclasses import dataclass, asdict
from .sni_2847 import (beta1, phi_flexure, rho_min_beam,
                       rho_max_tension_controlled,
                       effective_depth, min_clear_spacing,
                       EPS_CU)
from .rebar import select_bars, bar_area


@dataclass
class FlexureInput:
    b_mm: float              # lebar balok
    h_mm: float              # tinggi balok
    fc_MPa: float            # f'c
    fy_MPa: float            # fy
    Mu_kNm: float            # momen ultimate (positif atau negatif)
    cover_mm: float = 40.0   # selimut beton (SNI 2847:2019: 40mm utk exposed)
    d_stirrup_mm: float = 10.0
    d_main_est_mm: float = 22.0  # estimasi diameter tulangan utama (iterasi)
    d_agg_mm: float = 20.0


@dataclass
class FlexureResult:
    # Input
    b_mm: float
    h_mm: float
    fc_MPa: float
    fy_MPa: float
    Mu_kNm: float
    d_mm: float

    # Batasan
    rho_min: float
    rho_max: float
    As_min_mm2: float
    As_max_mm2: float

    # Hasil iterasi
    As_required_mm2: float
    bars: dict               # {'n':, 'd':, 'As':}
    As_provided_mm2: float

    # Cek penampang
    a_mm: float
    c_mm: float
    eps_t: float
    phi: float
    Mn_kNm: float
    phiMn_kNm: float
    status: str              # 'OK' atau 'NG'
    message: str

    # Kontrol detailing
    spacing_ok: bool
    n_bars_per_layer: int
    width_check_ok: bool

    def to_dict(self):
        return asdict(self)


def design_beam_flexure(inp: FlexureInput) -> FlexureResult:
    """Desain tulangan lentur balok SNI 2847:2019.
    
    Alur:
    1. Hitung d efektif (estimasi dulu)
    2. Hitung ρmin, ρmax → As_min, As_max
    3. Hitung As_required dari Mu (asumsi φ = 0.9 dulu)
    4. Pilih kombinasi batang
    5. Iterasi: hitung a, c, εt, φ aktual, Mn
    6. Verifikasi φMn >= Mu
    7. Kontrol spasi & lebar
    """
    b = inp.b_mm
    h = inp.h_mm
    fc = inp.fc_MPa
    fy = inp.fy_MPa
    Mu = abs(inp.Mu_kNm)  # pakai nilai absolut untuk desain

    # 1. d efektif (iterasi awal)
    d = effective_depth(h, inp.cover_mm, inp.d_stirrup_mm, inp.d_main_est_mm)

    # 2. Batasan
    rmin = rho_min_beam(fc, fy)
    rmax = rho_max_tension_controlled(fc, fy)
    As_min = rmin * b * d
    As_max = rmax * b * d

    # 3. As_required dari Mu
    # Asumsi awal φ = 0.90 (tension-controlled)
    # Mu = φ · As · fy · (d - a/2), a = As·fy/(0.85·fc·b)
    # → selesaikan kuadratik untuk As
    phi_assumed = 0.90
    Rn = Mu * 1e6 / (phi_assumed * b * d**2)  # N/mm²
    # ρ = (0.85·fc/fy)·[1 - sqrt(1 - 2·Rn/(0.85·fc))]
    term = 1.0 - 2.0 * Rn / (0.85 * fc)
    if term < 0:
        # penampang tidak cukup — perlu diperbesar
        return _make_fail(inp, d, rmin, rmax, As_min, As_max,
                          "Penampang terlalu kecil untuk Mu — perbesar b/h")
    rho_req = (0.85 * fc / fy) * (1.0 - math.sqrt(term))
    As_req = rho_req * b * d

    # Terapkan batas
    As_req = max(As_req, As_min)
    # Cek terhadap As_max
    if As_req > As_max:
        return _make_fail(inp, d, rmin, rmax, As_min, As_max,
                          f"As_required ({As_req:.0f}) > As_max ({As_max:.0f}) — "
                          "perbesar penampang atau pakai tulangan rangkap")

    # 4. Pilih batang
    bars = select_bars(As_req, min_n=2, prefer_d=inp.d_main_est_mm)
    if bars is None:
        return _make_fail(inp, d, rmin, rmax, As_min, As_max,
                          "Tidak ada kombinasi batang yang cocok")
    As_prov = bars['As']
    d_actual = bars['d']

    # Recompute d dengan diameter aktual
    d = effective_depth(h, inp.cover_mm, inp.d_stirrup_mm, d_actual)

    # 5. Iterasi: hitung a, c, εt, φ aktual
    a = As_prov * fy / (0.85 * fc * b)
    c = a / beta1(fc)
    eps_t = EPS_CU * (d - c) / c
    phi = phi_flexure(eps_t, fy)

    # Mn
    Mn = As_prov * fy * (d - a / 2) / 1e6  # kN·m
    phiMn = phi * Mn

    # 6. Verifikasi
    status = 'OK' if phiMn >= Mu else 'NG'
    if status == 'NG':
        message = f"φMn ({phiMn:.1f}) < Mu ({Mu:.1f}) — perlu tulangan tambahan"
    else:
        message = "OK"

    # 7. Kontrol detailing
    n_bars = bars['n']
    d_bar = bars['d']
    # Lebar minimum untuk 1 layer: n·d + (n-1)·spacing + 2·cover + 2·d_stirrup
    min_spacing = min_clear_spacing(d_bar, inp.d_agg_mm)
    # Asumsi 2 layer kalau n > (b - 2·cover - 2·d_stirrup) / (d + spacing)
    max_per_layer = int((b - 2*inp.cover_mm - 2*inp.d_stirrup_mm + min_spacing)
                        / (d_bar + min_spacing))
    max_per_layer = max(1, max_per_layer)
    n_layers = math.ceil(n_bars / max_per_layer)
    spacing_ok = n_layers == 1  # simple check: muat 1 layer?
    width_check_ok = (n_bars * d_bar +
                      max(n_bars - 1, 0) * min_spacing +
                      2 * inp.cover_mm + 2 * inp.d_stirrup_mm) <= b

    return FlexureResult(
        b_mm=b, h_mm=h, fc_MPa=fc, fy_MPa=fy, Mu_kNm=Mu, d_mm=d,
        rho_min=rmin, rho_max=rmax,
        As_min_mm2=As_min, As_max_mm2=As_max,
        As_required_mm2=As_req,
        bars=bars, As_provided_mm2=As_prov,
        a_mm=a, c_mm=c, eps_t=eps_t, phi=phi,
        Mn_kNm=Mn, phiMn_kNm=phiMn,
        status=status, message=message,
        spacing_ok=spacing_ok,
        n_bars_per_layer=n_bars if n_layers == 1 else -1,
        width_check_ok=width_check_ok,
    )


def _make_fail(inp, d, rmin, rmax, As_min, As_max, msg):
    """Helper untuk mengembalikan result dengan status NG."""
    return FlexureResult(
        b_mm=inp.b_mm, h_mm=inp.h_mm, fc_MPa=inp.fc_MPa,
        fy_MPa=inp.fy_MPa, Mu_kNm=abs(inp.Mu_kNm), d_mm=d,
        rho_min=rmin, rho_max=rmax,
        As_min_mm2=As_min, As_max_mm2=As_max,
        As_required_mm2=0.0, bars={}, As_provided_mm2=0.0,
        a_mm=0.0, c_mm=0.0, eps_t=0.0, phi=0.65,
        Mn_kNm=0.0, phiMn_kNm=0.0,
        status='NG', message=msg,
        spacing_ok=False, n_bars_per_layer=-1, width_check_ok=False,
    )
