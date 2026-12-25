"""Profil baja tambahan — WF besar, SHS, RHS, Channel."""
from .steel_profiles import SteelProfile

WF_LARGE = {
    'WF700x300x13x24': SteelProfile('WF700x300x13x24', 'WF', 700, 300, 13, 24,
        23550, 1750e6, 108e6, 272.6, 67.7, 5500e3, 1040e3, 5000e3, 719e3),
    'WF800x300x14x26': SteelProfile('WF800x300x14x26', 'WF', 800, 300, 14, 26,
        27070, 2470e6, 117e6, 302.1, 65.7, 6780e3, 1170e3, 6180e3, 780e3),
    'WF900x300x16x28': SteelProfile('WF900x300x16x28', 'WF', 900, 300, 16, 28,
        31040, 3370e6, 126e6, 329.5, 63.7, 8280e3, 1330e3, 7490e3, 841e3),
}

H_LARGE = {
    'H350x350x12x19': SteelProfile('H350x350x12x19', 'H', 350, 350, 12, 19,
        17390, 409e6, 136e6, 153.5, 88.4, 2610e3, 776e3, 2340e3, 777e3),
    'H400x400x13x21': SteelProfile('H400x400x13x21', 'H', 400, 400, 13, 21,
        21870, 664e6, 224e6, 174.2, 101.2, 3650e3, 1120e3, 3320e3, 1120e3),
}

SHS_PROFILES = {
    'SHS100x100x6.3': SteelProfile('SHS100x100x6.3', 'SHS', 100, 100, 6.3, 6.3,
        2334, 3.36e6, 3.36e6, 37.9, 37.9, 72.1e3, 72.1e3, 67.2e3, 67.2e3),
    'SHS150x150x8': SteelProfile('SHS150x150x8', 'SHS', 150, 150, 8, 8,
        4477, 15.4e6, 15.4e6, 58.6, 58.6, 223e3, 223e3, 205e3, 205e3),
    'SHS200x200x10': SteelProfile('SHS200x200x10', 'SHS', 200, 200, 10, 10,
        7523, 45.5e6, 45.5e6, 77.8, 77.8, 520e3, 520e3, 455e3, 455e3),
    'SHS250x250x12': SteelProfile('SHS250x250x12', 'SHS', 250, 250, 12, 12,
        11170, 108e6, 108e6, 98.3, 98.3, 995e3, 995e3, 863e3, 863e3),
    'SHS300x300x14': SteelProfile('SHS300x300x14', 'SHS', 300, 300, 14, 14,
        15820, 221e6, 221e6, 118.2, 118.2, 1650e3, 1650e3, 1470e3, 1470e3),
}

RHS_PROFILES = {
    'RHS200x100x8': SteelProfile('RHS200x100x8', 'RHS', 200, 100, 8, 8,
        4495, 24.5e6, 7.66e6, 73.8, 41.3, 284e3, 117e3, 245e3, 153e3),
    'RHS250x150x10': SteelProfile('RHS250x150x10', 'RHS', 250, 150, 10, 10,
        7523, 63.7e6, 27.0e6, 92.0, 59.9, 583e3, 269e3, 510e3, 360e3),
    'RHS300x200x12': SteelProfile('RHS300x200x12', 'RHS', 300, 200, 12, 12,
        11170, 144e6, 71.4e6, 113.5, 79.9, 1100e3, 524e3, 958e3, 714e3),
}

CHANNEL_PROFILES = {
    'C150x75x6.5x10': SteelProfile('C150x75x6.5x10', 'C', 150, 75, 6.5, 10,
        2280, 8.62e6, 0.86e6, 61.5, 19.4, 117e3, 22.4e3, 115e3, 32.8e3),
    'C200x75x7x11': SteelProfile('C200x75x7x11', 'C', 200, 75, 7, 11,
        3010, 19.1e6, 1.15e6, 79.7, 19.5, 191e3, 29.9e3, 191e3, 42.1e3),
}

ALL_EXTRA_PROFILES = {
    **WF_LARGE, **H_LARGE,
    **SHS_PROFILES, **RHS_PROFILES, **CHANNEL_PROFILES,
}