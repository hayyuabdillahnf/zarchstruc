"""Helper SVG primitives."""


class SVG:
    def __init__(self, width, height, bg='#ffffff'):
        self.width = width
        self.height = height
        self.bg = bg
        self.elements = []

    def add(self, elem):
        self.elements.append(elem)
        return self

    def line(self, x1, y1, x2, y2, stroke='#000', width=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return self.add(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, fill='none', stroke='#000', width=1):
        return self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def circle(self, cx, cy, r, fill='none', stroke='#000', width=1):
        return self.add(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')

    def text(self, x, y, s, size=12, anchor='start', fill='#000',
             weight='normal'):
        return self.add(
            f'<text x="{x}" y="{y}" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{fill}" font-weight="{weight}" '
            f'font-family="Consolas,monospace">{s}</text>')

    def path(self, d, stroke='#000', width=1, fill='none'):
        return self.add(
            f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" '
            f'fill="{fill}"/>')

    def polygon(self, points, fill='none', stroke='#000', width=1):
        pts = ' '.join(f'{x},{y}' for x, y in points)
        return self.add(
            f'<polygon points="{pts}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')

    def render(self):
        body = '\n  '.join(self.elements)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{self.width}" height="{self.height}" '
                f'viewBox="0 0 {self.width} {self.height}">\n'
                f'  <rect width="100%" height="100%" fill="{self.bg}"/>\n'
                f'  {body}\n</svg>')