"""Visualisasi SVG untuk Streamlit."""
from .svg_utils import SVG


def draw_beam_with_load(L_m, w_kN_per_m, profile_name=""):
    W, H = 800, 350
    svg = SVG(W, H, bg='white')
    margin = 80
    beam_y = 180
    x0, x1 = margin, W - margin
    L_px = x1 - x0

    svg.rect(x0, beam_y - 12, L_px, 24, fill='#d0d8e0', stroke='#333', width=2)
    svg.polygon([(x0, beam_y + 12), (x0 - 15, beam_y + 35), (x0 + 15, beam_y + 35)], fill='#333')
    svg.polygon([(x1, beam_y + 12), (x1 - 15, beam_y + 35), (x1 + 15, beam_y + 35)],
                fill='white', stroke='#333', width=2)
    svg.line(x1 - 20, beam_y + 38, x1 + 20, beam_y + 38, stroke='#333', width=2)

    n = 20
    for i in range(n):
        x = x0 + i * L_px / (n - 1)
        svg.line(x, beam_y - 55, x, beam_y - 18, stroke='#e74c3c', width=1.5)
        svg.polygon([(x, beam_y - 12), (x - 4, beam_y - 22), (x + 4, beam_y - 22)], fill='#e74c3c')
    svg.line(x0, beam_y - 55, x1, beam_y - 55, stroke='#e74c3c', width=2)
    svg.text(W / 2, beam_y - 65, f"w = {w_kN_per_m} kN/m",
             size=13, anchor='middle', fill='#e74c3c', weight='bold')

    svg.line(x0, beam_y + 70, x1, beam_y + 70, stroke='#666', width=1)
    svg.line(x0, beam_y + 65, x0, beam_y + 75, stroke='#666', width=1)
    svg.line(x1, beam_y + 65, x1, beam_y + 75, stroke='#666', width=1)
    svg.text(W / 2, beam_y + 90, f"L = {L_m} m", size=13, anchor='middle', fill='#666')
    svg.text(W / 2, 30, f"Balok Sederhana — {profile_name}",
             size=15, anchor='middle', weight='bold')
    return svg.render()


def draw_moment_diagram(L_m, Mu_kNm, title="Diagram Momen"):
    W, H = 800, 250
    svg = SVG(W, H, bg='white')
    margin = 80
    baseline = 50
    x0, x1 = margin, W - margin
    L_px = x1 - x0
    max_h = 150
    svg.line(x0, baseline, x1, baseline, stroke='#333', width=2)

    pts = []
    for i in range(50):
        r = i / 49
        M_val = 4 * r * (1 - r) * Mu_kNm
        pts.append((x0 + r * L_px, baseline + (M_val / Mu_kNm) * max_h))
    poly = [(x0, baseline)] + pts + [(x1, baseline)]
    svg.polygon(poly, fill='#ffa726', stroke='#e67e22', width=2)

    mid_x = (x0 + x1) / 2
    max_y = baseline + max_h
    svg.circle(mid_x, max_y, 5, fill='#e67e22')
    svg.text(mid_x, max_y + 20, f"Mu = {Mu_kNm:.1f} kN·m",
             size=12, anchor='middle', fill='#e67e22', weight='bold')
    svg.text(W / 2, 25, title, size=14, anchor='middle', weight='bold')
    return svg.render()


def draw_truss_diagram(geom, forces_kN, title="Truss"):
    W, H = 900, 400
    svg = SVG(W, H, bg='white')
    xs = [n['x'] for n in geom.nodes]
    ys = [n['y'] for n in geom.nodes]
    minX, maxX = min(xs), max(xs)
    minY, maxY = min(ys), max(ys)

    margin = 80
    scale_x = (W - 2 * margin) / (maxX - minX) if maxX > minX else 1
    scale_y = (H - 2 * margin - 50) / (maxY - minY) if maxY > minY else 1
    scale = min(scale_x, scale_y)
    ox = margin - minX * scale
    oy = H - margin - 50 + minY * scale

    def P(x, y):
        return ox + x * scale, oy - y * scale

    max_abs = max((abs(f) for f in forces_kN), default=1.0)
    if max_abs < 1e-6:
        max_abs = 1.0

    for el, f in zip(geom.elements, forces_kN):
        n1 = next(n for n in geom.nodes if n['id'] == el['n1'])
        n2 = next(n for n in geom.nodes if n['id'] == el['n2'])
        x1, y1 = P(n1['x'], n1['y'])
        x2, y2 = P(n2['x'], n2['y'])
        intensity = abs(f) / max_abs
        width = 1.5 + intensity * 4
        color = '#e74c3c' if f > 0 else '#3498db' if f < 0 else '#bdc3c7'
        svg.line(x1, y1, x2, y2, stroke=color, width=width)
        if intensity > 0.3 and el['type'] != 'vertical':
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            label = f"{f:.0f}" if abs(f) > 10 else f"{f:.1f}"
            svg.text(mx, my - 5, label, size=9, anchor='middle',
                     fill=color, weight='bold')

    for n in geom.nodes:
        x, y = P(n['x'], n['y'])
        svg.circle(x, y, 5, fill='#2c3e50', stroke='white', width=1)

    for sup in geom.supports:
        node = next(n for n in geom.nodes if n['id'] == sup['node'])
        x, y = P(node['x'], node['y'])
        if sup['fix_x'] and sup['fix_y']:
            svg.polygon([(x, y), (x - 12, y + 18), (x + 12, y + 18)], fill='#2c3e50')
        else:
            svg.polygon([(x, y), (x - 12, y + 18), (x + 12, y + 18)],
                        fill='white', stroke='#2c3e50', width=2)
            svg.line(x - 15, y + 22, x + 15, y + 22, stroke='#2c3e50', width=2)

    svg.text(W / 2, 25, title, size=15, anchor='middle', weight='bold')
    svg.text(W - 200, 50, "— Tarik (positif)", size=10, fill='#e74c3c')
    svg.text(W - 200, 65, "— Tekan (negatif)", size=10, fill='#3498db')
    return svg.render()


def draw_rc_beam_section(b_mm, h_mm, n_top, d_top, n_bot, d_bot,
                          d_stirrup, cover, title="Balok Beton"):
    W, H = 400, 450
    svg = SVG(W, H, bg='white')
    scale = 0.55
    ox = (W - b_mm * scale) / 2
    oy = 80

    svg.rect(ox, oy, b_mm * scale, h_mm * scale, fill='#f5f5f5', stroke='#333', width=2)
    st_off = cover * scale
    svg.rect(ox + st_off, oy + st_off,
             b_mm * scale - 2 * st_off, h_mm * scale - 2 * st_off,
             fill='none', stroke='#2c7fb8', width=2)

    def _draw_bars(n, d, cy_pos):
        r = d / 2 * scale
        if n == 2:
            xs = [ox + (cover + d_stirrup + d/2) * scale,
                  ox + (b_mm - cover - d_stirrup - d/2) * scale]
        else:
            inner_l = ox + (cover + d_stirrup + d/2) * scale
            inner_r = ox + (b_mm - cover - d_stirrup - d/2) * scale
            step = (inner_r - inner_l) / (n - 1) if n > 1 else 0
            xs = [inner_l + i * step for i in range(n)]
        for cx in xs:
            svg.circle(cx, cy_pos, r, fill='#d32f2f', stroke='#000', width=0.5)

    _draw_bars(n_top, d_top, oy + (cover + d_stirrup + d_top / 2) * scale)
    _draw_bars(n_bot, d_bot, oy + (h_mm - cover - d_stirrup - d_bot / 2) * scale)

    svg.text(W / 2, oy - 15, f"{int(b_mm)} mm", size=11, anchor='middle', fill='#666')
    svg.text(ox + b_mm * scale + 20, oy + h_mm * scale / 2,
             f"{int(h_mm)}", size=11, fill='#666')

    ly = oy + h_mm * scale + 30
    svg.circle(60, ly, 5, fill='#d32f2f')
    svg.text(75, ly + 4, f"Atas: {n_top}D{d_top}", size=10)
    svg.circle(60, ly + 25, 5, fill='#d32f2f')
    svg.text(75, ly + 29, f"Bawah: {n_bot}D{d_bot}", size=10)
    svg.rect(55, ly + 42, 10, 10, fill='none', stroke='#2c7fb8', width=2)
    svg.text(75, ly + 51, f"Sengkang: D{int(d_stirrup)}", size=10)
    svg.text(W / 2, 30, title, size=14, anchor='middle', weight='bold')
    return svg.render()