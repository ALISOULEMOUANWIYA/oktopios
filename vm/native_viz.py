"""
native_viz.py — Graphiques et dessin tortue pour Oktopios, rendus en SVG.

Namespaces :
  * `Chart`  — graphiques (ligne, barres, camembert, nuage de points) rendus en
               SVG (chaîne de caractères) sans aucune dépendance externe.
  * `Turtle` — graphisme « tortue » (avance/tourne/crayon) exporté en SVG.

Le SVG est un simple texte : on peut l'afficher dans un navigateur, l'enregistrer
avec `Chart.save` / `Turtle.save`, ou l'intégrer au site Oktopios Learn.
"""
import math as _math
import html as _html

from . ast_nodes import OktopiosList as _OktopiosList

_PALETTE = ["#4f46e5", "#06b6d4", "#10b981", "#f59e0b", "#ef4444",
            "#8b5cf6", "#ec4899", "#14b8a6", "#f97316", "#64748b"]


def _esc(s):
    return _html.escape(str(s))


def _num(x):
    return float(x)


# =====================================================================
#  CHART — graphiques → SVG
# =====================================================================

def _svg_open(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="sans-serif">')


def _chart_title(title, w):
    if not title:
        return ""
    return f'<text x="{w/2}" y="24" text-anchor="middle" font-size="16" font-weight="bold">{_esc(title)}</text>'


def _chart_bar(labels, values, title="", w=480, h=320):
    labels = [str(l) for l in labels]
    values = [_num(v) for v in values]
    pad_l, pad_b, pad_t, pad_r = 40, 40, 40, 20
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    vmax = max(values + [0]) or 1
    n = len(values) or 1
    bw = plot_w / n * 0.7
    gap = plot_w / n
    parts = [_svg_open(w, h), _chart_title(title, w)]
    # axes
    parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h-pad_b}" stroke="#999"/>')
    parts.append(f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#999"/>')
    for i, v in enumerate(values):
        bh = (v / vmax) * plot_h
        x = pad_l + i * gap + (gap - bw) / 2
        y = (h - pad_b) - bh
        color = _PALETTE[i % len(_PALETTE)]
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{color}"/>')
        parts.append(f'<text x="{x+bw/2:.1f}" y="{h-pad_b+14:.1f}" text-anchor="middle" font-size="11">{_esc(labels[i] if i < len(labels) else i)}</text>')
        parts.append(f'<text x="{x+bw/2:.1f}" y="{y-4:.1f}" text-anchor="middle" font-size="10" fill="#555">{v:g}</text>')
    parts.append("</svg>")
    return "".join(parts)


def _chart_line(values, title="", w=480, h=320):
    values = [_num(v) for v in values]
    pad_l, pad_b, pad_t, pad_r = 40, 40, 40, 20
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    vmax = max(values + [0]) or 1
    vmin = min(values + [0])
    rng = (vmax - vmin) or 1
    n = len(values)
    parts = [_svg_open(w, h), _chart_title(title, w)]
    parts.append(f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h-pad_b}" stroke="#999"/>')
    parts.append(f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#999"/>')
    pts = []
    for i, v in enumerate(values):
        x = pad_l + (plot_w * (i / (n - 1)) if n > 1 else 0)
        y = (h - pad_b) - ((v - vmin) / rng) * plot_h
        pts.append(f"{x:.1f},{y:.1f}")
    if pts:
        parts.append(f'<polyline fill="none" stroke="{_PALETTE[0]}" stroke-width="2" points="{" ".join(pts)}"/>')
        for p in pts:
            x, y = p.split(",")
            parts.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{_PALETTE[0]}"/>')
    parts.append("</svg>")
    return "".join(parts)


def _chart_scatter(points, title="", w=480, h=320):
    pts = [(_num(p[0]), _num(p[1])) for p in points]
    pad = 40
    plot_w = w - 2 * pad
    plot_h = h - 2 * pad
    xs = [p[0] for p in pts] or [0]
    ys = [p[1] for p in pts] or [0]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    xr = (xmax - xmin) or 1
    yr = (ymax - ymin) or 1
    parts = [_svg_open(w, h), _chart_title(title, w)]
    parts.append(f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h-pad}" stroke="#999"/>')
    parts.append(f'<line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{h-pad}" stroke="#999"/>')
    for (px, py) in pts:
        cx = pad + ((px - xmin) / xr) * plot_w
        cy = (h - pad) - ((py - ymin) / yr) * plot_h
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{_PALETTE[1]}" opacity="0.8"/>')
    parts.append("</svg>")
    return "".join(parts)


def _chart_pie(labels, values, title="", w=360, h=360):
    labels = [str(l) for l in labels]
    values = [_num(v) for v in values]
    total = sum(values) or 1
    cx, cy = w / 2, h / 2 + 10
    r = min(w, h) / 2 - 40
    parts = [_svg_open(w, h), _chart_title(title, w)]
    angle = -_math.pi / 2  # départ en haut
    for i, v in enumerate(values):
        frac = v / total
        a2 = angle + frac * 2 * _math.pi
        x1 = cx + r * _math.cos(angle)
        y1 = cy + r * _math.sin(angle)
        x2 = cx + r * _math.cos(a2)
        y2 = cy + r * _math.sin(a2)
        large = 1 if frac > 0.5 else 0
        color = _PALETTE[i % len(_PALETTE)]
        parts.append(
            f'<path d="M{cx:.1f},{cy:.1f} L{x1:.1f},{y1:.1f} '
            f'A{r:.1f},{r:.1f} 0 {large} 1 {x2:.1f},{y2:.1f} Z" '
            f'fill="{color}" stroke="#fff" stroke-width="1"/>'
        )
        # légende
        ly = 30 + i * 18
        parts.append(f'<rect x="10" y="{ly-10}" width="12" height="12" fill="{color}"/>')
        pct = frac * 100
        lab = labels[i] if i < len(labels) else str(i)
        parts.append(f'<text x="28" y="{ly}" font-size="11">{_esc(lab)} ({pct:.0f}%)</text>')
        angle = a2
    parts.append("</svg>")
    return "".join(parts)


def _chart_save(svg, path):
    with open(str(path), "w", encoding="utf-8") as f:
        f.write(str(svg))
    return str(path)


CHART_NS = {
    "bar":     lambda labels, values, title="": _chart_bar(labels, values, title),
    "line":    lambda values, title="": _chart_line(values, title),
    "scatter": lambda points, title="": _chart_scatter(points, title),
    "pie":     lambda labels, values, title="": _chart_pie(labels, values, title),
    "save":    lambda svg, path: _chart_save(svg, path),
}


# =====================================================================
#  TURTLE — graphisme tortue → SVG
# =====================================================================

class TurtleObj:
    def __init__(self, width=400, height=400):
        self.width = int(width)
        self.height = int(height)
        self.x = self.width / 2
        self.y = self.height / 2
        self.heading = 0.0       # degrés, 0 = est, sens trigonométrique
        self.pen = True
        self.color = "#111111"
        self.pen_width = 2
        self.segments = []       # (x1, y1, x2, y2, color, width)

    def _move(self, nx, ny):
        if self.pen:
            self.segments.append((self.x, self.y, nx, ny, self.color, self.pen_width))
        self.x, self.y = nx, ny

    def forward(self, d):
        rad = _math.radians(self.heading)
        self._move(self.x + d * _math.cos(rad), self.y - d * _math.sin(rad))

    def goto(self, x, y):
        self._move(float(x), float(y))

    def to_svg(self):
        parts = [_svg_open(self.width, self.height),
                 f'<rect width="{self.width}" height="{self.height}" fill="white"/>']
        for (x1, y1, x2, y2, col, wdt) in self.segments:
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{_esc(col)}" stroke-width="{wdt}" stroke-linecap="round"/>'
            )
        parts.append("</svg>")
        return "".join(parts)

    def __repr__(self):
        return f"Turtle(pos=({self.x:.0f},{self.y:.0f}), cap={self.heading:.0f}°, {len(self.segments)} traits)"

    def __str__(self):
        return self.__repr__()


TURTLE_NS = {
    "new":      lambda width=400, height=400: TurtleObj(width, height),
    "forward":  lambda t, d: (t.forward(_num(d)), True)[1],
    "backward": lambda t, d: (t.forward(-_num(d)), True)[1],
    "left":     lambda t, deg: (setattr(t, "heading", t.heading + _num(deg)), True)[1],
    "right":    lambda t, deg: (setattr(t, "heading", t.heading - _num(deg)), True)[1],
    "goto":     lambda t, x, y: (t.goto(x, y), True)[1],
    "penUp":    lambda t: (setattr(t, "pen", False), True)[1],
    "penDown":  lambda t: (setattr(t, "pen", True), True)[1],
    "setColor": lambda t, c: (setattr(t, "color", str(c)), True)[1],
    "setWidth": lambda t, w: (setattr(t, "pen_width", int(w)), True)[1],
    "setHeading": lambda t, deg: (setattr(t, "heading", _num(deg)), True)[1],
    "position": lambda t: _OktopiosList([t.x, t.y]),
    "heading":  lambda t: t.heading,
    "toSVG":    lambda t: t.to_svg(),
    "save":     lambda t, path: _chart_save(t.to_svg(), path),
}


NativeVizFuncs = {
    "Chart":  CHART_NS,
    "Turtle": TURTLE_NS,
}
