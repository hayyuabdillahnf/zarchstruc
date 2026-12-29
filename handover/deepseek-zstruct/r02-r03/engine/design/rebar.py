"""Database diameter tulangan & helper luas penampang."""
import math

# Diameter tulangan standar (mm) — SNI/SNI-standar pasar Indonesia
REBAR_DIAMETERS = [10, 12, 13, 16, 19, 22, 25, 28, 32, 36, 40]
STIRRUP_DIAMETERS = [8, 10, 12, 13]


def bar_area(d_mm: float) -> float:
    """Luas satu batang tulangan (mm²)."""
    return math.pi * d_mm**2 / 4.0


def total_area(n: int, d_mm: float) -> float:
    """Luas total n batang tulangan diameter d (mm²)."""
    return n * bar_area(d_mm)


def select_bars(As_required_mm2: float, min_n: int = 2,
                allowed=None, prefer_d=None):
    """Pilih kombinasi batang yang memenuhi As_required.
    
    Returns: dict {n, d, As} atau None kalau tidak ada yang cocok.
    
    Strategi: coba diameter dari prefer_d (kalau ada), lalu semua
    diameter, cari n minimal yang As-nya >= required.
    """
    if allowed is None:
        allowed = REBAR_DIAMETERS

    candidates = []
    for d in allowed:
        a_one = bar_area(d)
        n_needed = math.ceil(As_required_mm2 / a_one)
        n_use = max(n_needed, min_n)
        As_prov = total_area(n_use, d)
        candidates.append({
            'n': n_use, 'd': d, 'As': As_prov,
            'excess_pct': (As_prov - As_required_mm2) / As_required_mm2 * 100
        })

    # Filter yang As >= required
    valid = [c for c in candidates if c['As'] >= As_required_mm2]
    if not valid:
        return None

    # Prefer diameter tertentu kalau diminta
    if prefer_d is not None:
        pref = [c for c in valid if c['d'] == prefer_d]
        if pref:
            return min(pref, key=lambda c: c['As'])

    # Default: pilih yang excess paling kecil (ekonomis)
    return min(valid, key=lambda c: c['excess_pct'])
