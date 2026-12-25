"""Tutorial interaktif — kasus contoh untuk mahasiswa arsitektur."""

TUTORIAL_CASES = {
    'auditorium': {
        'title': '🏛️ Auditorium 24 m — Baja Truss',
        'description': 'Auditorium kampus bentang 24 m, atap baja truss, '
                       'beban 18 kN/m.',
        'steps': [
            '1. Buka tab "Bangunan" → pilih tipe struktur "Baja Truss"',
            '2. Isi bentang 24 m, tinggi 3 m, beban 18 kN/m, BJ41',
            '3. Klik Analisa → lihat profil terpilih & defleksi',
            '4. Cek: defleksi L/300, apakah aman?',
            '5. Buka tab "Pilihan Desain" → bandingkan Ekonomis/Estetis/Ringan',
            '6. Pilih opsi, tambahkan ke hasil → export PDF',
        ],
        'tips': [
            'Bentang lebar: defleksi yang mengontrol, bukan kekuatan!',
            'Pratt paling efisien, Warren paling estetis.',
        ],
    },
    'kantor': {
        'title': '🏢 Kantor 3 Lantai — Portal Baja',
        'description': 'Kantor 3 lantai, bentang 9 m, tinggi lantai 3.5 m.',
        'steps': [
            '1. Buka tab "Bangunan (Portal 2D)"',
            '2. Isi 1 bentang × 3 lantai, bentang 9 m, tinggi 3.5 m',
            '3. Pilih balok WF400, kolom H300, BJ37',
            '4. Beban lantai 15 kN/m → Analisa',
            '5. Lihat M, V, N maks → lanjut ke tab "Kolom Baja"',
        ],
        'tips': [
            'Kolom baja harus dicek dengan interaksi P-M (tab Kolom Baja).',
        ],
    },
    'rumah': {
        'title': '🏠 Rumah Tinggal 6 m — Beton',
        'description': 'Rumah 1 lantai, bentang 6 m, beban 15 kN/m.',
        'steps': [
            '1. Buka tab "Beton" → Balok',
            '2. Isi bentang 6 m, b=300, h=500, fc=25, fy=400, beban 25 kN/m',
            '3. Lihat tulangan: 3D22 + D10-200',
            '4. Cek kolom: 400×400, 6D19, Pu=500 kN',
        ],
        'tips': [
            'Balok beton 300×500 mm standar untuk bentang 6 m.',
        ],
    },
}


def get_tutorial_case(key):
    if key not in TUTORIAL_CASES:
        raise KeyError(f"Kasus '{key}' tidak ada")
    return TUTORIAL_CASES[key]


def list_tutorial_cases():
    return list(TUTORIAL_CASES.keys())