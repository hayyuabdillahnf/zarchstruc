"""Cek lendutan (serviceability) SNI."""
from dataclasses import dataclass, asdict
import math


@dataclass
class DeflectionResult:
    L_mm: float
    delta_mm: float
    ratio: float
    limit_ratio: int
    limit_mm: float
    usage_percent: float
    status: str
    message: str

    def to_dict(self):
        return asdict(self)


def check_deflection(L_mm, delta_mm, limit_ratio=240):
    if not all(math.isfinite(v) for v in (L_mm, delta_mm, limit_ratio)) or min(L_mm, limit_ratio) <= 0:
        raise ValueError('Bentang dan limit harus positif; semua nilai finite')
    delta_mm = abs(delta_mm)
    limit_mm = L_mm / limit_ratio
    usage = delta_mm / limit_mm * 100
    status = 'OK' if delta_mm <= limit_mm else 'NG'
    ratio = L_mm / delta_mm if delta_mm > 0 else float('inf')
    message = (f"δ={delta_mm:.1f} mm (L/{ratio:.0f}) vs "
               f"batas L/{limit_ratio}={limit_mm:.1f} mm → "
               f"{'AMAN' if status=='OK' else 'NG'} ({usage:.0f}%)")
    return DeflectionResult(
        L_mm, delta_mm, round(ratio, 1), limit_ratio,
        round(limit_mm, 1), round(usage, 1), status, message,
    )


SNI_LIMITS = {
    'balok_baja_utama': 240,
    'balok_baja_atap': 240,
    'balok_baja_dengan_plafon': 360,
    'balok_beton': 240,
    'balok_beton_atap': 180,
    'kantilever': 180,
    'truss_baja': 300,
}