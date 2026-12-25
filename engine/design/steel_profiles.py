"""Profil baja standar + material SNI 1729:2020."""
from dataclasses import dataclass


@dataclass
class SteelProfile:
    name: str
    profile_type: str
    h_mm: float
    b_mm: float
    tw_mm: float
    tf_mm: float
    A_mm2: float
    Ix_mm4: float
    Iy_mm4: float
    rx_mm: float
    ry_mm: float
    Zx_mm3: float
    Zy_mm3: float
    Sx_mm3: float
    Sy_mm3: float


WF_PROFILES = {
    'WF150x75x5x7': SteelProfile('WF150x75x5x7', 'WF', 150, 75, 5, 7,
        1785, 6.66e6, 0.494e6, 61.1, 16.6, 88.8e3, 13.2e3, 88.8e3, 13.2e3),
    'WF200x100x5.5x8': SteelProfile('WF200x100x5.5x8', 'WF', 200, 100, 5.5, 8,
        2772, 19.0e6, 1.34e6, 82.9, 22.0, 190e3, 26.8e3, 190e3, 26.8e3),
    'WF250x125x6x9': SteelProfile('WF250x125x6x9', 'WF', 250, 125, 6, 9,
        3757, 40.5e6, 2.94e6, 103.8, 27.9, 324e3, 47.0e3, 324e3, 47.0e3),
    'WF300x150x6.5x9': SteelProfile('WF300x150x6.5x9', 'WF', 300, 150, 6.5, 9,
        4678, 72.1e6, 5.08e6, 124.2, 32.9, 481e3, 67.7e3, 481e3, 67.7e3),
    'WF350x175x7x11': SteelProfile('WF350x175x7x11', 'WF', 350, 175, 7, 11,
        6314, 136e6, 9.84e6, 146.8, 39.5, 778e3, 112e3, 778e3, 112e3),
    'WF400x200x8x13': SteelProfile('WF400x200x8x13', 'WF', 400, 200, 8, 13,
        8412, 237e6, 17.4e6, 168.0, 45.4, 1190e3, 174e3, 1190e3, 174e3),
    'WF500x200x10x16': SteelProfile('WF500x200x10x16', 'WF', 500, 200, 10, 16,
        11420, 478e6, 21.4e6, 204.6, 43.3, 1910e3, 214e3, 1910e3, 214e3),
    'WF600x200x11x17': SteelProfile('WF600x200x11x17', 'WF', 600, 200, 11, 17,
        13440, 776e6, 22.8e6, 240.0, 41.2, 2590e3, 228e3, 2590e3, 228e3),
}

H_PROFILES = {
    'H100x100x6x8': SteelProfile('H100x100x6x8', 'H', 100, 100, 6, 8,
        2190, 3.83e6, 1.34e6, 41.8, 24.7, 76.6e3, 26.8e3, 76.6e3, 26.8e3),
    'H150x150x7x10': SteelProfile('H150x150x7x10', 'H', 150, 150, 7, 10,
        4016, 16.4e6, 5.63e6, 63.9, 37.5, 219e3, 75.1e3, 219e3, 75.1e3),
    'H200x200x8x12': SteelProfile('H200x200x8x12', 'H', 200, 200, 8, 12,
        6353, 47.2e6, 16.0e6, 86.2, 50.2, 472e3, 160e3, 472e3, 160e3),
    'H250x250x9x14': SteelProfile('H250x250x9x14', 'H', 250, 250, 9, 14,
        9218, 108e6, 36.5e6, 108.2, 62.9, 867e3, 292e3, 867e3, 292e3),
    'H300x300x10x15': SteelProfile('H300x300x10x15', 'H', 300, 300, 10, 15,
        11980, 204e6, 67.5e6, 130.5, 75.1, 1360e3, 450e3, 1360e3, 450e3),
}

STEEL_MATERIALS = {
    'BJ37':  {'fy': 240, 'fu': 370, 'E': 200000, 'G': 77000},
    'BJ41':  {'fy': 250, 'fu': 410, 'E': 200000, 'G': 77000},
    'BJ50':  {'fy': 290, 'fu': 500, 'E': 200000, 'G': 77000},
    'BJ55':  {'fy': 410, 'fu': 550, 'E': 200000, 'G': 77000},
    'A36':   {'fy': 250, 'fu': 400, 'E': 200000, 'G': 77000},
    'A992':  {'fy': 345, 'fu': 450, 'E': 200000, 'G': 77000},
    'SS400': {'fy': 245, 'fu': 400, 'E': 200000, 'G': 77000},
}

PHI = {
    'tension_yield':   0.90,
    'tension_rupture': 0.75,
    'compression':     0.90,
    'flexure':         0.90,
    'shear':           1.00,
    'bolted_bearing':  0.75,
    'welded':          0.75,
}


def get_profile(name: str) -> SteelProfile:
    for db in (WF_PROFILES, H_PROFILES):
        if name in db:
            return db[name]
    raise KeyError(f"Profil '{name}' tidak ada")


def list_profiles(profile_type: str = None):
    all_p = {**WF_PROFILES, **H_PROFILES}
    if profile_type is None:
        return list(all_p.keys())
    return [k for k, v in all_p.items() if v.profile_type == profile_type]


def get_material(grade: str) -> dict:
    if grade not in STEEL_MATERIALS:
        raise KeyError(f"Mutu '{grade}' tidak dikenal")
    return STEEL_MATERIALS[grade]