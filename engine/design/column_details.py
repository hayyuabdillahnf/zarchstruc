"""Detail tulangan kolom."""
from dataclasses import dataclass, asdict
from .rebar import bar_area


@dataclass
class TieInput:
    b_mm: float
    h_mm: float
    d_bar_long_mm: float
    d_bar_tie_mm: float = 10.0
    tie_type: str = 'tied'


@dataclass
class TieResult:
    b_mm: float
    h_mm: float
    d_bar_long_mm: float
    d_bar_tie_mm: float
    n_legs: int
    s_max_mm: float
    s_recommended_mm: float
    Av_tie_min_mm2: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def design_column_ties(inp: TieInput) -> TieResult:
    b_min = min(inp.b_mm, inp.h_mm)
    s_max = min(16 * inp.d_bar_long_mm, 48 * inp.d_bar_tie_mm, b_min, 300.0)
    n_legs = 2
    Av = n_legs * bar_area(inp.d_bar_tie_mm)
    s_rec = max(int(s_max // 25 * 25), 100.0)
    status = 'OK' if inp.d_bar_tie_mm >= 10.0 else 'WARN'
    message = f"Tie D{int(inp.d_bar_tie_mm)}-{int(s_rec)} ({n_legs} kaki)"

    return TieResult(
        inp.b_mm, inp.h_mm, inp.d_bar_long_mm, inp.d_bar_tie_mm,
        n_legs, s_max, s_rec, Av, status, message,
    )


def slenderness_check(b_mm, h_mm, Lu_mm, k=1.0, M1=None, M2=None):
    r = 0.3 * max(b_mm, h_mm)
    kLu_r = k * Lu_mm / r
    limit = 22.0
    status = 'OK' if kLu_r <= limit else 'WARN'
    return {
        'r_mm': r,
        'kLu_r': kLu_r,
        'limit': limit,
        'status': status,
        'message': ('Short column' if status == 'OK' else
                    f'Langsing — kLu/r={kLu_r:.1f} > {limit:.1f}'),
    }