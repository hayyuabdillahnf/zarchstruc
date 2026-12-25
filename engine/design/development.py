"""Development length, splice, hook."""
import math
from dataclasses import dataclass, asdict


@dataclass
class DevLengthInput:
    d_bar_mm: float
    fc_MPa: float
    fy_MPa: float
    condition: str = 'tension'
    psi_t: float = 1.0
    psi_e: float = 1.0
    psi_s: float = None
    lam: float = 1.0
    As_required_mm2: float = 0.0
    As_provided_mm2: float = 0.0
    splice_class: str = None


@dataclass
class DevLengthResult:
    d_bar_mm: float
    fc_MPa: float
    fy_MPa: float
    condition: str
    ld_mm: float
    ld_rule: str
    ldh_mm: float
    ldh_rule: str
    splice_class: str
    splice_length_mm: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def ld_tension(db, fc, fy, psi_t=1.0, psi_e=1.0, psi_s=None, lam=1.0):
    if psi_s is None:
        psi_s = 0.8 if db <= 19 else 1.0
    if db <= 19:
        denom = 2.1 * lam * math.sqrt(fc)
        rule = "ld = fy·ψt·ψe·ψs/(2.1·λ·√f'c)·db (db≤19)"
    else:
        denom = 1.7 * lam * math.sqrt(fc)
        rule = "ld = fy·ψt·ψe·ψs/(1.7·λ·√f'c)·db (db≥22)"
    ld = max((fy * psi_t * psi_e * psi_s) / denom * db, 300.0)
    return ld, rule


def ld_compression(db, fc, fy, lam=1.0):
    ld = max((0.24 * fy) / (lam * math.sqrt(fc)) * db, 200.0)
    return ld, "ld = (0.24·fy)/(λ·√f'c)·db, min 200"


def ldh_hook(db, fc, fy, psi_e=1.0, psi_r=1.0, psi_o=1.0, lam=1.0):
    ldh = max((fy * psi_e * psi_r * psi_o) / (55 * lam * math.sqrt(fc)) * (db ** 1.5),
              8 * db, 150.0)
    return ldh, "ldh = fy·ψe·ψr·ψo/(55·λ·√f'c)·db^1.5, min 8db"


def design_development(inp: DevLengthInput) -> DevLengthResult:
    if inp.condition == 'tension':
        ld, ld_rule = ld_tension(inp.d_bar_mm, inp.fc_MPa, inp.fy_MPa,
                                 inp.psi_t, inp.psi_e, inp.psi_s, inp.lam)
    elif inp.condition == 'compression':
        ld, ld_rule = ld_compression(inp.d_bar_mm, inp.fc_MPa, inp.fy_MPa, inp.lam)
    else:
        raise ValueError(f"condition harus 'tension' atau 'compression'")
    ldh, ldh_rule = ldh_hook(inp.d_bar_mm, inp.fc_MPa, inp.fy_MPa)

    if inp.splice_class is not None:
        splice_cls = inp.splice_class
    else:
        if (inp.As_required_mm2 > 0 and inp.As_provided_mm2 > 0
                and inp.As_provided_mm2 >= 2.0 * inp.As_required_mm2):
            splice_cls = 'A'
        else:
            splice_cls = 'B'

    if inp.condition == 'tension':
        ls = 1.0 * ld if splice_cls == 'A' else 1.3 * ld
    else:
        ls = max(ld, 300.0)

    return DevLengthResult(
        inp.d_bar_mm, inp.fc_MPa, inp.fy_MPa, inp.condition,
        ld, ld_rule, ldh, ldh_rule, splice_cls, ls, 'OK',
        f"ld={ld:.0f}, ldh={ldh:.0f}, splice {splice_cls}={ls:.0f} mm",
    )