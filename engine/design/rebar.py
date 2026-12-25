"""Database diameter tulangan & helper luas penampang."""
import math

REBAR_DIAMETERS = [10, 12, 13, 16, 19, 22, 25, 28, 32, 36, 40]
STIRRUP_DIAMETERS = [8, 10, 12, 13]


def bar_area(d_mm: float) -> float:
    return math.pi * d_mm**2 / 4.0


def total_area(n: int, d_mm: float) -> float:
    return n * bar_area(d_mm)


def select_bars(As_required_mm2, min_n=2, allowed=None, prefer_d=None):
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
    valid = [c for c in candidates if c['As'] >= As_required_mm2]
    if not valid:
        return None
    if prefer_d is not None:
        pref = [c for c in valid if c['d'] == prefer_d]
        if pref:
            return min(pref, key=lambda c: c['As'])
    return min(valid, key=lambda c: c['excess_pct'])