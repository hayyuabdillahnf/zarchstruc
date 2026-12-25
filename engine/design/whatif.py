"""What-If Lab — sensitivity analyzer."""
from dataclasses import dataclass, asdict
from typing import Callable, List


@dataclass
class SensitivityPoint:
    x_value: float
    y_primary: float
    y_secondary: float
    status: str


@dataclass
class WhatIfResult:
    param_name: str
    param_unit: str
    base_value: float
    baseline_primary: float
    baseline_secondary: float
    baseline_status: str
    points: List[SensitivityPoint]
    delta_percent: float
    direction: str
    insight: str
    recommendation: str

    def to_dict(self):
        return asdict(self)


def analyze_sensitivity(func, param_name, param_unit, base_value,
                        sweep_values, primary_label='Defleksi (mm)',
                        secondary_label='Baja (kg)'):
    baseline = func(base_value)
    points = []
    for x in sweep_values:
        try:
            r = func(x)
            points.append(SensitivityPoint(x, r['primary'], r['secondary'], r['status']))
        except Exception:
            continue

    if not points:
        return WhatIfResult(
            param_name, param_unit, base_value, 0, 0, 'NG',
            [], 0, '-', 'Tidak ada data', '-')

    extreme = max(points, key=lambda p: abs(p.y_primary))
    delta_pct = (abs(extreme.y_primary - baseline['primary'])
                 / baseline['primary'] * 100 if baseline['primary'] != 0 else 0)
    direction = 'increase' if extreme.y_primary > baseline['primary'] else 'decrease'

    if direction == 'increase':
        insight = (f"Kalau {param_name} diubah ke {extreme.x_value:.2f} {param_unit}, "
                   f"{primary_label} naik {delta_pct:.1f}% "
                   f"({baseline['primary']:.1f} → {extreme.y_primary:.1f}).")
    else:
        insight = (f"Kalau {param_name} diubah ke {extreme.x_value:.2f} {param_unit}, "
                   f"{primary_label} turun {delta_pct:.1f}% "
                   f"({baseline['primary']:.1f} → {extreme.y_primary:.1f}).")

    if extreme.status == 'NG' and baseline['status'] == 'OK':
        rec = f"⚠️ Hati-hati: di {extreme.x_value:.2f} {param_unit}, hasil NG."
    elif extreme.status == 'OK' and baseline['status'] == 'NG':
        rec = f"💡 Solusi: ubah {param_name} ke {extreme.x_value:.2f} {param_unit}."
    elif extreme.y_secondary < baseline['secondary'] * 0.9:
        rec = f"✅ Efisien: ubah ke {extreme.x_value:.2f} {param_unit} untuk hemat."
    else:
        rec = "Perubahan marginal."

    return WhatIfResult(
        param_name, param_unit, base_value,
        baseline['primary'], baseline['secondary'], baseline['status'],
        points, round(delta_pct, 1), direction, insight, rec,
    )


def sweep_around(base_value, n_points=9, percent_range=0.5):
    lo = base_value * (1 - percent_range)
    hi = base_value * (1 + percent_range)
    return [lo + i * (hi - lo) / (n_points - 1) for i in range(n_points)]