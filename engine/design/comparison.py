"""Comparison Mode — Baja vs Beton."""
from dataclasses import dataclass, asdict, field
from typing import List, Optional


@dataclass
class MaterialResult:
    material: str
    element_type: str
    subtype: str
    profile: str
    height_m: float
    weight_kg: float
    est_cost_juta: float
    deflection_mm: float
    L_over_delta: float
    status: str
    construction_time_days: int
    complexity: str
    aesthetic_score: int
    aesthetic_notes: str
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


@dataclass
class ComparisonResult:
    span_m: float
    load_kN_per_m: float
    baja: Optional[MaterialResult]
    beton: Optional[MaterialResult]
    winner_weight: str
    winner_cost: str
    winner_aesthetic: str
    winner_speed: str
    recommendation_general: str
    recommendation_by_scenario: dict
    effective_range_baja: str
    effective_range_beton: str

    def to_dict(self):
        return asdict(self)


CONSTRUCTION_FACTORS = {
    'truss_steel': {
        'days_per_m': 0.4, 'complexity': 'sedang',
        'aesthetic': 4,
        'aesthetic_notes': 'Truss baja ekspos sangat estetis, terutama Warren.',
        'pros': ['Ringan — mudah diangkut', 'Cepat dipasang (prefabrikasi)',
                 'Estetis kalau ekspos', 'Tidak butuh bekisting'],
        'cons': ['Butuh proteksi kebakaran', 'Butuh perawatan anti-karat',
                 'Tidak monolitik'],
    },
    'beam_steel': {
        'days_per_m': 0.3, 'complexity': 'rendah',
        'aesthetic': 3,
        'aesthetic_notes': 'Balok WF fungsional. Estetis kalau diekspos.',
        'pros': ['Sederhana & cepat', 'Profil standar tersedia',
                 'Tidak butuh bekisting'],
        'cons': ['Butuh fireproofing', 'Butuh anti-karat'],
    },
    'beam_rc': {
        'days_per_m': 1.5, 'complexity': 'sedang',
        'aesthetic': 3,
        'aesthetic_notes': 'Beton ekspos bisa sangat estetis (brutalist).',
        'pros': ['Monolitik — tidak butuh sambungan', 'Tahan api alami',
                 'Tahan korosi', 'Massa termal baik'],
        'cons': ['Butuh bekisting', 'Butuh waktu curing',
                 'Berat — butuh pondasi lebih besar'],
    },
}


def _design_baja_truss(L_m, w, grade='BJ41', height_m=None):
    from .steel_truss import design_truss, TrussInput
    if height_m is None:
        height_m = L_m / 8.0
    n_panels = max(4, int(L_m / 3.0))
    if n_panels % 2 == 1:
        n_panels += 1
    try:
        res = design_truss(TrussInput(
            L_m=L_m, H_m=height_m, n_panels=n_panels,
            truss_type='pratt', material_grade=grade,
            w_load_kN_per_m=w, profile_type='SHS'))
    except Exception:
        return None
    f = CONSTRUCTION_FACTORS['truss_steel']
    return MaterialResult(
        'baja', 'truss', 'Pratt truss', res.final_profile, height_m,
        res.total_steel_kg, round(res.total_steel_kg * 18000 / 1e6, 1),
        res.max_deflection_mm, res.L_over_delta, res.status,
        int(L_m * f['days_per_m']), f['complexity'], f['aesthetic'],
        f['aesthetic_notes'], f['pros'], f['cons'],
    )


def _design_baja_beam(L_m, w, grade='BJ41'):
    from .steel_flexure import design_flexure, FlexureInput
    from .steel_profiles import WF_PROFILES
    from .steel_profiles_ext import WF_LARGE
    Mu = w * L_m**2 / 8
    all_wf = {**WF_PROFILES, **WF_LARGE}
    best = None
    for name, prof in all_wf.items():
        try:
            r = design_flexure(FlexureInput(name, grade, Mu, L_m * 1000))
        except Exception:
            continue
        if r.status == 'OK':
            if best is None or prof.A_mm2 < best[0].A_mm2:
                best = (prof, name, r)
    if best is None:
        return None
    prof, name, r = best
    f = CONSTRUCTION_FACTORS['beam_steel']
    weight = prof.A_mm2 * 1e-6 * L_m * 7850
    return MaterialResult(
        'baja', 'beam', 'Balok WF', name, prof.h_mm / 1000.0,
        round(weight, 0), round(weight * 18000 / 1e6, 1),
        r.delta_mm, r.L_over_delta, r.status,
        int(L_m * f['days_per_m']), f['complexity'], f['aesthetic'],
        f['aesthetic_notes'], f['pros'], f['cons'],
    )


def _design_beton_beam(L_m, w, fc=25, fy=400):
    from .beam_flexure import design_beam_flexure, FlexureInput
    from .beam_shear import design_beam_shear, ShearInput
    Mu = w * L_m**2 / 8
    Vu = w * L_m / 2
    candidates = [(300, 500), (300, 600), (350, 700), (400, 800),
                  (400, 900), (500, 1000), (400, 1100), (500, 1200)]
    best = None
    for b, h in candidates:
        try:
            flex = design_beam_flexure(FlexureInput(
                b, h, fc, fy, Mu, 40, 10, 22))
            shear = design_beam_shear(ShearInput(
                b, h, fc, fy, Vu, flex.d_mm, 10, 2))
        except Exception:
            continue
        if flex.status == 'OK' and shear.status == 'OK':
            area = b * h
            if best is None or area < best[0]:
                best = (area, b, h, flex, shear)
    if best is None:
        return None
    _, b, h, flex, shear = best
    vol_m3 = L_m * (b / 1000) * (h / 1000)
    beton_kg = vol_m3 * 2400
    besi_kg = vol_m3 * 120
    total_kg = beton_kg + besi_kg
    total_cost = vol_m3 * 1_200_000 / 1e6 + besi_kg * 15_000 / 1e6

    E_beton = 4700 * (fc ** 0.5)
    I = b * h**3 / 12
    L_mm = L_m * 1000
    delta = 5 * w * L_mm**4 / (384 * E_beton * I)
    L_over_delta = L_mm / delta if delta > 0 else float('inf')

    f = CONSTRUCTION_FACTORS['beam_rc']
    return MaterialResult(
        'beton', 'beam_rc', 'Balok beton', 
        f'{b}×{h} mm, {flex.bars["n"]}D{flex.bars["d"]}',
        h / 1000.0, round(total_kg, 0), round(total_cost, 1),
        round(delta, 1), L_over_delta, 'OK',
        int(L_m * f['days_per_m'] + 28), f['complexity'],
        f['aesthetic'], f['aesthetic_notes'], f['pros'], f['cons'],
    )


def compare_baja_vs_beton(L_m, w, grade_baja='BJ41', fc_beton=25, fy_beton=400):
    if L_m >= 15:
        baja = _design_baja_truss(L_m, w, grade_baja)
    else:
        baja = _design_baja_beam(L_m, w, grade_baja)
    beton = _design_beton_beam(L_m, w, fc_beton, fy_beton)

    if baja and beton:
        winner_weight = ('baja' if baja.weight_kg < beton.weight_kg * 0.8 else
                         'beton' if beton.weight_kg < baja.weight_kg * 0.8 else 'tie')
        winner_cost = ('baja' if baja.est_cost_juta < beton.est_cost_juta * 0.85 else
                       'beton' if beton.est_cost_juta < baja.est_cost_juta * 0.85 else 'tie')
        winner_aesthetic = ('baja' if baja.aesthetic_score > beton.aesthetic_score else
                            'beton' if beton.aesthetic_score > baja.aesthetic_score else 'tie')
        winner_speed = ('baja' if baja.construction_time_days < beton.construction_time_days else
                        'beton' if beton.construction_time_days < baja.construction_time_days else 'tie')
    else:
        winner_weight = winner_cost = winner_aesthetic = winner_speed = '-'

    if not baja and not beton:
        rec = "Kedua material tidak memenuhi."
    elif not baja:
        rec = "Baja tidak efisien — beton lebih cocok."
    elif not beton:
        rec = "Beton tidak efisien — baja lebih cocok."
    elif L_m < 10:
        rec = (f"Untuk bentang {L_m} m, kedua material layak. "
               f"Baja lebih cepat, beton lebih murah jangka panjang.")
    elif L_m < 20:
        rec = (f"Untuk bentang {L_m} m, baja lebih ringan dan cepat. "
               f"Beton lebih murah material tapi lebih lama & berat.")
    else:
        rec = (f"Untuk bentang {L_m} m, baja (truss) jauh lebih efisien. "
               f"Beton mulai tidak praktis.")

    scenarios = {}
    if L_m >= 15:
        scenarios = {'gudang': 'baja', 'auditorium': 'baja', 'showroom': 'baja'}
    else:
        scenarios = {'gudang': 'baja' if baja else 'beton',
                     'kantor': 'beton', 'rumah': 'beton', 'ruko': 'beton'}

    return ComparisonResult(
        L_m, w, baja, beton,
        winner_weight, winner_cost, winner_aesthetic, winner_speed,
        rec, scenarios,
        "6–40 m (WF 6–12m, Truss 12–40m)",
        "3–15 m (di atas 15m mulai tidak efisien)",
    )