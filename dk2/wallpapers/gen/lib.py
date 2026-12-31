"""Shared palette and drawing helpers. Every scene is an SVG string, 380 x 520."""
import math

W, H = 380, 520

# One collection, one ink box.
INK, NAVY = "#17141A", "#14233F"
RED, DEEP = "#D7301F", "#AE2217"
GOLD, OCHRE, PALE = "#F4B62C", "#D4881B", "#FFDC82"
CREAM, SAND = "#F6EAD2", "#E3CFA8"
TEAL, PINE = "#1F6B67", "#0F3D40"
CORAL = "#EE7F5C"
BRONZE = "#94500F"

SONG = "font-family='Songti SC' font-weight='900'"
HEI = "font-family='PingFang SC' font-weight='600'"


def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def poly(pts):
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def path(d, fill="none", stroke=None, sw=0, extra=""):
    s = f" stroke='{stroke}' stroke-width='{sw}' stroke-linecap='round' stroke-linejoin='round'" if stroke else ""
    return f"<path d='{d}' fill='{fill}'{s} {extra}/>"


def circle(cx, cy, r, fill="none", stroke=None, sw=0, extra=""):
    s = f" stroke='{stroke}' stroke-width='{sw}'" if stroke else ""
    return f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{fill}'{s} {extra}/>"


def ellipse(cx, cy, rx, ry, fill, rot=0):
    return f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{fill}' transform='rotate({rot} {cx} {cy})'/>"


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{rx}' fill='{fill}' {extra}/>"


def group(body, tr):
    return f"<g transform='{tr}'>{body}</g>"


def btc(cx, cy, h, color, rot=10):
    """The generic bitcoin sign, drawn as fat strokes so it survives a tiny screen."""
    d = ("M20 9H45a20 20 0 0 1 0 41H22 M45 50h4a20.500 20.500 0 0 1 0 41H20 M25 9V91 M12 9H25 M12 91H25 "
         "")
    ticks = "M27 -8V9 M50 -8V9 M27 91V108 M50 91V108"
    k = h / 114
    return (f"<g transform='translate({cx} {cy}) rotate({rot}) scale({k:.4f}) translate(-41 -50)'>"
            f"<path d='{d}' fill='none' stroke='{color}' stroke-width='15' stroke-linejoin='round'/>"
            f"<path d='{ticks}' fill='none' stroke='{color}' stroke-width='12'/></g>")


def coin(cx, cy, r, face=GOLD, rim=OCHRE, mark=BRONZE, rot=10, depth=0):
    s = ""
    if depth:
        s += circle(cx, cy + depth, r, rim) + rect(cx - r, cy, 2 * r, depth, rim)
    s += circle(cx, cy, r, face)
    s += circle(cx, cy, r * .8, "none", rim, max(2.5, r * .07))
    return s + btc(cx, cy, r * 1.08, mark, rot)


def ribbon(spine, width):
    """Closed outline around a centre line; width(t) is the half width at t in 0..1."""
    left, right, n = [], [], len(spine)
    for i, (x, y) in enumerate(spine):
        x0, y0 = spine[max(0, i - 1)]
        x1, y1 = spine[min(n - 1, i + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        w = width(i / (n - 1))
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1]) + "Z", left, right


def text(s, x, y, size, fill, font=SONG, anchor="middle", extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' {font} fill='{fill}' text-anchor='{anchor}' {extra}>{s}</text>"


def cloud(x, y, k, fill, line, sw=5):
    """Auspicious cloud: three lobes on a flat base, with curl lines."""
    d = "M0 40a22 22 0 0 1 12 -40a30 30 0 0 1 54 -10a24 24 0 0 1 40 14a19 19 0 0 1 6 36Z"
    c = "M22 26a11 11 0 1 1 10 -14 M50 26a16 16 0 1 1 16 -22 M84 28a11 11 0 1 1 11 -13"
    return group(path(d, fill) + path(c, "none", line, sw), f"translate({x} {y}) scale({k})")
