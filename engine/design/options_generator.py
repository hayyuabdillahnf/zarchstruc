"""Options Generator — 3 opsi desain."""
from dataclasses import dataclass, asdict, field
from typing import List, Optional


@dataclass
class DesignOption:
    rank: int
    label: str
    tagline: str
    icon: str
    element_type: str
    truss_type: Optional[str]
    profile: str
    height_m: float
    n_panels: Optional[int]
    total_steel_kg: float
    est_cost_juta: float
    deflection_mm: float
    L_over_delta: float
    max_tension_kN: float
    max_compression_kN: float
    status: str
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    best_for: str = ''

    def to_dict(self):
        return asdict(self)


@dataclass
class OptionsResult:
    span_m: float
    load_kN_per_m: float
    material_grade: str
    element_type: str
    options: List[DesignOption]
    recommendation: str
    cheapest: str
    lightest: str
    most_aesthetic: str

    def to_dict(self):
        return asdict(self)


def _gen_truss_option(truss_type, L_m, w, grade, height_m, n_panels, profile_type='SHS'):
    from .steel_truss import design_truss, TrussInput
    try:
        res = design_truss(TrussInput(
            L_m=L_m, H_m=height_m, n_panels=n_panels,
            truss_type=truss_type, material_grade=grade,
            w_load_kN_per_m=w, profile_type=profile_type,
        ))
    except Exception:
        return None
    return DesignOption(
        0, '', '', '', 'truss', truss_type, res.final_profile,
        height_m, n_panels, res.total_steel_kg,
        round(res.total_steel_kg * 18000 / 1e6, 1),
        res.max_deflection_mm, res.L_over_delta,
        res.max_tension_kN, res.max_compression_kN, res.status,
    )


def _gen_beam_option(L_m, w, grade, bracing_m=None):
    from .steel_flexure import design_flexure, FlexureInput
    from .steel_profiles import WF_PROFILES
    from .steel_profiles_ext import WF_LARGE
    Mu = w * L_m**2 / 8
    Lb_mm = (bracing_m if bracing_m else L_m) * 1000
    all_wf = {**WF_PROFILES, **WF_LARGE}
    best = None
    for name, prof in all_wf.items():
        try:
            r = design_flexure(FlexureInput(name, grade, Mu, Lb_mm, span_mm=L_m*1000))
        except Exception:
            continue
        if r.status == 'OK':
            if best is None or prof.A_mm2 < best[0].A_mm2:
                best = (prof, name, r)
    if best is None:
        return None
    prof, name, r = best
    weight = prof.A_mm2 * 1e-6 * L_m * 7850
    return DesignOption(
        0, '', '', '', 'beam_steel', None, name,
        prof.h_mm / 1000.0, None, round(weight, 0),
        round(weight * 18000 / 1e6, 1),
        r.delta_mm, r.L_over_delta, 0, 0, r.status,
    )


def generate_truss_options(L_m, w, grade='BJ41', height_m=None):
    if height_m is None:
        height_m = L_m / 8.0
    n_panels = max(4, int(L_m / 3.0))
    if n_panels % 2 == 1:
        n_panels += 1

    options = []
    opt_eco = _gen_truss_option('pratt', L_m, w, grade, height_m, n_panels)
    if opt_eco:
        opt_eco.rank, opt_eco.label, opt_eco.icon = 1, "EKONOMIS", "🏆"
        opt_eco.tagline = "Total baja paling ringan — hemat biaya"
        opt_eco.pros = ["Total baja minimum", "Biaya material paling murah",
                        "Pratt — efisien untuk gravitasi"]
        opt_eco.cons = ["Bentuk standar (kurang estetis)"]
        opt_eco.best_for = "Gudang, workshop, bangunan industri"
        options.append(opt_eco)

    opt_aes = _gen_truss_option('warren', L_m, w, grade, height_m * 0.85, n_panels)
    if opt_aes:
        opt_aes.rank, opt_aes.label, opt_aes.icon = 2, "ESTETIS", "✨"
        opt_aes.tagline = "Warren zigzag — elegan, ikonik"
        opt_aes.pros = ["Warren zigzag — paling estetis",
                        "Tinggi lebih rendah (ramping)",
                        "Bagus untuk plafon terlihat"]
        opt_aes.cons = ["Total baja sedikit lebih berat (~10–15%)"]
        opt_aes.best_for = "Showroom, hall, kantor dengan plafon ekspos"
        options.append(opt_aes)

    opt_lig = _gen_truss_option('pratt', L_m, w, grade,
                                 height_m * 1.25, n_panels + 2)
    if opt_lig:
        opt_lig.rank, opt_lig.label, opt_lig.icon = 3, "RINGAN", "🪶"
        opt_lig.tagline = "Tinggi lebih besar, profil lebih kecil"
        opt_lig.pros = ["Profil terkecil — ringan diangkut",
                        "Defleksi kecil (tinggi besar)",
                        "Cocok kalau ruang tinggi tersedia"]
        opt_lig.cons = ["Tinggi truss lebih besar",
                        "Estetika lebih 'tinggi kurus'"]
        opt_lig.best_for = "Ruang dengan plafon tinggi, atrium"
        options.append(opt_lig)

    if not options:
        return OptionsResult(
            L_m, w, grade, 'truss', [],
            "Tidak ada opsi. Perbesar bentang atau kecilkan beban.",
            '-', '-', '-')

    cheapest = min(options, key=lambda o: o.total_steel_kg)
    lightest = min(options, key=lambda o: o.deflection_mm)
    aesthetic = next((o for o in options if o.truss_type == 'warren'), options[0])

    rec = (f"💡 Untuk bentang {L_m} m beban {w} kN/m, "
           f"opsi **{cheapest.label}** paling hemat. "
           f"Kalau estetika penting, pilih **ESTETIS**. "
           f"Kalau ruang vertikal terbatas, pilih **EKONOMIS**.")

    return OptionsResult(
        L_m, w, grade, 'truss', options, rec,
        cheapest.label, lightest.label, aesthetic.label,
    )


def generate_beam_options(L_m, w, grade='BJ41', bracing_m=None):
    options = []
    opt_default = _gen_beam_option(L_m, w, grade, bracing_m)
    if opt_default:
        opt_default.rank, opt_default.label, opt_default.icon = 1, "STANDAR", "🏆"
        opt_default.tagline = "Tanpa bracing khusus — paling sederhana"
        opt_default.pros = ["Tanpa bracing tambahan", "Profil standar WF"]
        opt_default.cons = ["Profil mungkin besar", "Defleksi lebih besar"]
        opt_default.best_for = "Konstruksi umum, plafon tertutup"
        options.append(opt_default)

    opt_bracing = _gen_beam_option(L_m, w, grade, bracing_m=3.0)
    if opt_bracing:
        opt_bracing.rank, opt_bracing.label, opt_bracing.icon = 2, "DENGAN BRACING", "🔧"
        opt_bracing.tagline = "Bracing lateral setiap 3 m — profil lebih kecil"
        opt_bracing.pros = ["Profil lebih kecil", "LTB terkendali"]
        opt_bracing.cons = ["Butuh bracing tambahan", "Konstruksi lebih kompleks"]
        opt_bracing.best_for = "Ruang dengan plafon ekspos"
        options.append(opt_bracing)

    if not options:
        return OptionsResult(
            L_m, w, grade, 'beam_steel', [],
            "Tidak ada opsi.", '-', '-', '-')

    cheapest = min(options, key=lambda o: o.total_steel_kg)
    lightest = min(options, key=lambda o: o.deflection_mm)
    rec = (f"💡 Opsi **{cheapest.label}** paling ekonomis. "
           f"Untuk profil tipis, pilih **DENGAN BRACING**.")
    return OptionsResult(
        L_m, w, grade, 'beam_steel', options, rec,
        cheapest.label, lightest.label,
        'DENGAN BRACING' if len(options) > 1 else '-',
    )