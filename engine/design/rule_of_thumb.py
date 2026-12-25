"""Rule of thumb untuk arsitek — Intuition Engine."""
from dataclasses import dataclass, asdict
import math


@dataclass
class RuleOfThumb:
    element_type: str
    span_m: float
    material: str
    height_ideal_m: float
    height_min_m: float
    height_max_m: float
    height_ratio: str
    profile_hint: str
    profile_alt: str
    est_weight_kg: float
    est_cost_juta: float
    est_weight_per_m2: float
    controls: str
    warning: str
    tip: str
    confidence: str

    def to_dict(self):
        return asdict(self)


STEEL_COST_PER_KG = 18_000
CONCRETE_COST_PER_M3 = 1_200_000


def _confidence(span_m, element):
    if element == 'truss':
        if span_m <= 40: return 'tinggi'
        elif span_m <= 60: return 'sedang'
        return 'rendah'
    elif element == 'beam_steel':
        if span_m <= 30: return 'tinggi'
        elif span_m <= 40: return 'sedang'
        return 'rendah'
    elif element == 'beam_rc':
        if span_m <= 10: return 'tinggi'
        elif span_m <= 15: return 'sedang'
        return 'rendah'
    return 'sedang'


def rule_of_thumb_truss(span_m, material='BJ41'):
    h_ideal = span_m / 8.0
    h_min = span_m / 12.0
    h_max = span_m / 6.0

    if span_m <= 15:
        profile, profile_alt, est_kg = 'SHS100x100x6.3', 'SHS150x150x8', span_m * 18
    elif span_m <= 24:
        profile, profile_alt, est_kg = 'SHS150x150x8', 'SHS200x200x10', span_m * 25
    elif span_m <= 36:
        profile, profile_alt, est_kg = 'SHS200x200x10', 'SHS250x250x12', span_m * 35
    else:
        profile, profile_alt, est_kg = 'SHS250x250x12', 'SHS300x300x14', span_m * 50

    return RuleOfThumb(
        'truss', span_m, material,
        round(h_ideal, 2), round(h_min, 2), round(h_max, 2),
        'L/8 (ideal), L/12 (min), L/6 (maks)',
        profile, profile_alt, round(est_kg, 0),
        round(est_kg * STEEL_COST_PER_KG / 1e6, 1),
        round(est_kg / (span_m * span_m / 3), 1),
        'defleksi',
        "Defleksi biasanya mengontrol, bukan kekuatan. "
        "Untuk bentang lebar, perbesar tinggi truss lebih efektif "
        "daripada perbesar profil.",
        f"Tinggi ideal ≈ {h_ideal:.1f} m untuk bentang {span_m:.0f} m. "
        f"Jumlah panel ≈ {max(4, int(span_m/3))}. "
        f"Pratt paling efisien, Warren paling estetis.",
        _confidence(span_m, 'truss'),
    )


def rule_of_thumb_beam_steel(span_m, material='BJ41'):
    h_ideal = span_m / 22.0
    h_min = span_m / 28.0
    h_max = span_m / 18.0

    if span_m <= 8:
        profile, profile_alt, est_kg = 'WF200x100x5.5x8', 'WF250x125x6x9', span_m * 22
    elif span_m <= 12:
        profile, profile_alt, est_kg = 'WF300x150x6.5x9', 'WF350x175x7x11', span_m * 35
    elif span_m <= 18:
        profile, profile_alt, est_kg = 'WF400x200x8x13', 'WF500x200x10x16', span_m * 50
    elif span_m <= 24:
        profile, profile_alt, est_kg = 'WF600x200x11x17', 'WF700x300x13x24', span_m * 80
    else:
        profile, profile_alt, est_kg = 'WF800x300x14x26', 'WF900x300x16x28', span_m * 110

    return RuleOfThumb(
        'beam_steel', span_m, material,
        round(h_ideal, 2), round(h_min, 2), round(h_max, 2),
        'L/22 (ideal), L/28 (min)',
        profile, profile_alt, round(est_kg, 0),
        round(est_kg * STEEL_COST_PER_KG / 1e6, 1),
        round(est_kg / span_m, 1),
        'defleksi' if span_m > 15 else 'kekuatan',
        ("Untuk bentang > 15 m tanpa bracing lateral, LTB akan mengontrol. "
         "Tambahkan bracing atau perbesar profil." if span_m > 15 else
         "Defleksi biasanya masih dalam batas."),
        f"Tinggi ideal ≈ {h_ideal:.2f} m. Profil tipikal: {profile}.",
        _confidence(span_m, 'beam_steel'),
    )


def rule_of_thumb_beam_rc(span_m, material='K-300'):
    h_ideal = span_m / 12.0
    h_min = span_m / 16.0
    h_max = span_m / 10.0
    h_mm = int(h_ideal * 1000)
    b_mm = max(200, int(h_mm * 0.5))
    vol_m3 = span_m * (b_mm / 1000) * (h_mm / 1000)
    weight_kg = vol_m3 * 2400
    steel_kg = vol_m3 * 120

    return RuleOfThumb(
        'beam_rc', span_m, material,
        round(h_ideal, 2), round(h_min, 2), round(h_max, 2),
        'L/12 (ideal), L/16 (min)',
        f'{b_mm}×{h_mm} mm', f'{b_mm+50}×{h_mm+50} mm',
        round(weight_kg + steel_kg, 0),
        round(vol_m3 * CONCRETE_COST_PER_M3 / 1e6
              + steel_kg * STEEL_COST_PER_KG / 1e6, 1),
        round((weight_kg + steel_kg) / span_m, 1),
        'lentur' if span_m <= 8 else 'defleksi',
        ("Untuk bentang > 10 m, pertimbangkan balok T atau prategang. "
         "Beton bertulang biasa mulai tidak efisien." if span_m > 10 else
         "Balok beton bertulang standar — aman untuk bentang ini."),
        f"Penampang ideal ≈ {b_mm}×{h_mm} mm. Tulangan tipikal: 3D22–4D22.",
        _confidence(span_m, 'beam_rc'),
    )


def rule_of_thumb_column_steel(height_m, load_kN=500, material='BJ41'):
    if load_kN < 300:
        profile, est_kg_per_m = 'H150x150x7x10', 32
    elif load_kN < 800:
        profile, est_kg_per_m = 'H200x200x8x12', 50
    elif load_kN < 1500:
        profile, est_kg_per_m = 'H250x250x9x14', 72
    elif load_kN < 2500:
        profile, est_kg_per_m = 'H300x300x10x15', 94
    else:
        profile, est_kg_per_m = 'H350x350x12x19', 137
    est_kg = height_m * est_kg_per_m

    return RuleOfThumb(
        'column_steel', height_m, material,
        height_m, height_m, height_m, '(tinggi = tinggi kolom)',
        profile, 'H400x400x13x21 (kalau lebih tinggi)',
        round(est_kg, 0),
        round(est_kg * STEEL_COST_PER_KG / 1e6, 1),
        round(est_kg_per_m, 1),
        'tekuk' if height_m > 5 else 'kekuatan',
        ("Kolom tinggi > 5 m: cek kelangsingan (KL/r). "
         "Pertimbangkan bracing atau perbesar profil." if height_m > 5 else
         "Kolom standar — kelangsingan biasanya tidak kritis."),
        f"Profil tipikal: {profile} untuk beban ~{load_kN:.0f} kN.",
        'sedang',
    )


def rule_of_thumb(element_type, span_m, **kwargs):
    if element_type == 'truss':
        return rule_of_thumb_truss(span_m, kwargs.get('material', 'BJ41'))
    elif element_type == 'beam_steel':
        return rule_of_thumb_beam_steel(span_m, kwargs.get('material', 'BJ41'))
    elif element_type == 'beam_rc':
        return rule_of_thumb_beam_rc(span_m, kwargs.get('material', 'K-300'))
    elif element_type == 'column_steel':
        return rule_of_thumb_column_steel(
            span_m, kwargs.get('load_kN', 500),
            kwargs.get('material', 'BJ41'))
    raise ValueError(f"element_type '{element_type}' tidak dikenal")