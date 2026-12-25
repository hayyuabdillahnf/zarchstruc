"""Preset template untuk proyek arsitektur umum."""

PRESETS = {
    'auditorium_24m': {
        'name': '🏛️ Auditorium 24 m',
        'category': 'Bentang lebar',
        'description': 'Auditorium kampus, bentang 24 m, baja',
        'beam': {'L': 24.0, 'w': 18.0, 'grade': 'BJ41', 'bracing': 24.0},
        'truss': {
            'type': 'pratt', 'L': 24.0, 'H': 3.0,
            'n_panels': 8, 'w': 18.0, 'grade': 'BJ41',
            'profile': 'SHS',
        },
    },
    'gudang_30m': {
        'name': '🏭 Gudang Industri 30 m',
        'category': 'Bentang sangat lebar',
        'description': 'Gudang industri, bentang 30 m, baja',
        'beam': {'L': 30.0, 'w': 12.0, 'grade': 'BJ37', 'bracing': 30.0},
        'truss': {
            'type': 'pratt', 'L': 30.0, 'H': 4.0,
            'n_panels': 10, 'w': 12.0, 'grade': 'BJ37',
            'profile': 'SHS',
        },
    },
    'hall_18m': {
        'name': '🎭 Hall / GOR 18 m',
        'category': 'Bentang sedang-lebar',
        'description': 'Hall serbaguna, bentang 18 m, baja',
        'beam': {'L': 18.0, 'w': 15.0, 'grade': 'BJ37', 'bracing': 18.0},
        'truss': {
            'type': 'warren', 'L': 18.0, 'H': 2.5,
            'n_panels': 8, 'w': 15.0, 'grade': 'BJ37',
            'profile': 'SHS',
        },
    },
    'showroom_15m': {
        'name': '🏪 Showroom 15 m',
        'category': 'Bentang lebar estetis',
        'description': 'Showroom, bentang 15 m, Warren (estetis)',
        'beam': {'L': 15.0, 'w': 10.0, 'grade': 'BJ37', 'bracing': 15.0},
        'truss': {
            'type': 'warren', 'L': 15.0, 'H': 2.0,
            'n_panels': 6, 'w': 10.0, 'grade': 'BJ37',
            'profile': 'SHS',
        },
    },
    'kantor_9m': {
        'name': '🏢 Kantor / Ruko 9 m',
        'category': 'Bentang sedang',
        'description': 'Kantor 3 lantai, bentang 9 m, baja ringan',
        'beam': {'L': 9.0, 'w': 20.0, 'grade': 'BJ37', 'bracing': 9.0},
        'truss': {
            'type': 'pratt', 'L': 9.0, 'H': 2.0,
            'n_panels': 6, 'w': 20.0, 'grade': 'BJ37',
            'profile': 'WF',
        },
    },
    'rumah_6m': {
        'name': '🏠 Rumah Tinggal 6 m',
        'category': 'Bentang kecil',
        'description': 'Rumah tinggal, bentang 6 m, baja ringan',
        'beam': {'L': 6.0, 'w': 15.0, 'grade': 'BJ37', 'bracing': 6.0},
        'truss': {
            'type': 'pratt', 'L': 6.0, 'H': 1.5,
            'n_panels': 4, 'w': 15.0, 'grade': 'BJ37',
            'profile': 'WF',
        },
    },
}


def get_preset(key):
    if key not in PRESETS:
        raise KeyError(f"Preset '{key}' tidak ada")
    return PRESETS[key]


def list_presets():
    return list(PRESETS.keys())