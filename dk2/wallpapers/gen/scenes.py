"""Scenes 01-07, 09, 10 as SVG. (08 is real pixel art, see pixel.py.)
The thread through all ten: one gold disc, playing a different part each time."""
import math
import random
from lib import *


def s01():
    """New Year 2027, year of the Goat: ram's head in front of the rising gold sun."""
    cx, cy = 190, 205
    o = rect(0, 0, W, H, RED)
    for i in range(16):
        a = i * 22.5 + 5.625 - 11.25
        o += path(poly([(cx, cy), pol(cx, cy, 480, a), pol(cx, cy, 480, a + 11.25)]) + "Z", "#C42A1B")
    o += rect(0, 470, W, 50, DEEP)
    for x, y, k in [(-34, 428, 1.25), (92, 446, 1.5), (258, 430, 1.35)]:
        o += cloud(x, y, k, DEEP, RED)
    o += circle(cx, cy, 104, GOLD)
    o += circle(cx, cy, 95, "none", PALE, 4)
    horn = ""
    hx, hy, n = 268, 192, 80
    sp = []
    for i in range(n):
        t = i / (n - 1)
        sp.append(pol(hx, hy, 61 - 50 * t, 205 + 530 * t))
    wid = lambda t: 15.5 * (1 - t) ** .75 + 3
    d, L, R = ribbon(sp, wid)
    horn += circle(hx, hy, 60, GOLD) + path(d, INK)
    for i in range(7, 58, 5):
        (x0, y0), (x1, y1) = L[i], R[i]
        f = .2
        horn += path(poly([(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), (x1 - (x1 - x0) * f, y1 - (y1 - y0) * f)]),
                     "none", GOLD, 4)
    ear = path("M214 226C246 236 268 254 272 282C244 284 220 266 210 244Z", CREAM) + \
        path("M232 246C246 252 256 262 260 272C246 270 236 262 230 252Z", CORAL)
    side = ear + horn
    o += side + group(side, "translate(380 0) scale(-1 1)")
    o += path("M168 268L190 322L212 268Z", SAND)
    o += path("M152 176C152 158 228 158 228 176C232 206 222 230 214 262C210 282 200 290 190 290"
              "C180 290 170 282 166 262C158 230 148 206 152 176Z", CREAM)
    for x, y, r in [(160, 168, 14), (220, 168, 14), (175, 158, 16), (205, 158, 16), (190, 170, 17)]:
        o += circle(x, y, r, "#FFF8E8")
    o += path("M160 214q9 -11 18 0 M202 214q9 -11 18 0", "none", INK, 5.5)
    o += circle(163, 230, 8, CORAL) + circle(217, 230, 8, CORAL)
    o += path("M178 254h24l-12 12Z", INK, INK, 4) + path("M190 266v7 M178 274q12 8 24 0", "none", INK, 4)
    for i, ch in enumerate("新年快乐"):
        o += text(ch, 70 + i * 80, 404, 80, CREAM)
    return o


def s02():
    """The affirmation as type that keeps growing: each line is richer than the last."""
    o = rect(0, 0, W, H, GOLD)
    for i in range(12):
        o += path(poly([(190, 560), pol(190, 560, 700, 183.75 + i * 15), pol(190, 560, 700, 191.25 + i * 15)]) + "Z", "#F9C64C")

    def line(s, x, base, w, h, fill, side, depth, sw):
        """Characters forced to w x h each, with a solid block of shade falling below."""
        body = ""
        k = 100
        for i, ch in enumerate(s):
            tr = f"translate({x + i * w:.1f} {base}) scale({w / k:.4f} {h / k:.4f})"
            at = f"transform='{tr}' stroke-linejoin='round' "
            for dy in range(depth, 0, -1):
                body += text(ch, 50, -10, 97, side, HEI, extra=f"transform='translate(0 {dy}) {tr}' stroke='{side}' stroke-width='{sw}'")
            body += text(ch, 50, -10, 97, fill, HEI, extra=at + f"stroke='{fill}' stroke-width='{sw}'")
        return body

    o += line("我能行", 24, 148, 45, 45, INK, INK, 0, 4)
    o += line("我有钱", 24, 214, 62, 62, INK, INK, 0, 4)
    o += line("我会越来越", 22, 286, 67.5, 66, INK, INK, 0, 4)
    o += line("有钱", 24, 424, 166, 134, RED, INK, 230, 3)
    # the coin who believes it
    o += circle(293, 164, 53, INK) + coin(289, 158, 53, "#FFF1CC", OCHRE, "#FFF1CC")
    o += path("M243 142H335", "none", INK, 7)
    o += path("M250 142h34v9a17 15 0 0 1 -34 0Z M294 142h34v9a17 15 0 0 1 -34 0Z", INK, INK, 3)
    o += path("M258 148l7 9 M302 148l7 9", "none", "#FFF1CC", 4)
    o += path("M270 184q22 13 38 -7", "none", INK, 6)
    return o


def s03():
    """To the moon - and the moon is the coin."""
    random.seed(7)
    o = rect(0, 0, W, H, NAVY)
    for x, y, r in [(40, 40, 5), (120, 70, 4), (338, 44, 6), (52, 150, 7), (30, 262, 4), (338, 372, 7), (228, 398, 4),
                    (290, 440, 5), (92, 214, 4), (200, 24, 4), (354, 330, 4), (268, 74, 4)]:
        o += path(f"M{x} {y - r * 1.7}L{x + r * .6} {y - r * .6}L{x + r * 1.7} {y}L{x + r * .6} {y + r * .6}L{x} {y + r * 1.7}"
                  f"L{x - r * .6} {y + r * .6}L{x - r * 1.7} {y}L{x - r * .6} {y - r * .6}Z", CREAM)
    mx, my, r = 228, 222, 122
    o += "<clipPath id='m'>" + circle(mx, my, r, "#000") + "</clipPath>"
    o += circle(mx, my, r, OCHRE)
    o += f"<g clip-path='url(#m)'>" + circle(mx + 20, my - 16, r, GOLD)
    for x, y, q in [(300, 150, 15), (318, 250, 20), (268, 318, 13), (164, 150, 12), (150, 214, 8), (206, 122, 7), (326, 192, 6)]:
        o += circle(x, y, q, OCHRE) + circle(x + 3, y + 3, q * .72, "#E5A123")
    o += "</g>" + btc(244, 212, 138, INK, 12)
    # smoke trail then rocket
    for x, y, q, c in [(30, 470, 52, SAND), (92, 486, 46, SAND), (150, 512, 42, SAND), (-4, 420, 34, SAND),
                       (24, 482, 50, CREAM), (84, 500, 44, CREAM), (142, 524, 38, CREAM), (62, 436, 27, CREAM), (76, 404, 17, CREAM)]:
        o += circle(x, y, q, c)
    b = path("M-15 60Q-20 92 0 118Q20 92 15 60Z", GOLD) + path("M-8 60Q-10 80 0 96Q10 80 8 60Z", CREAM)
    b += rect(-15, 54, 30, 12, OCHRE, 3)
    b += path("M-24 14Q-50 30 -46 68L-20 52Z M24 14Q50 30 46 68L20 52Z", DEEP)
    b += path("M0 -86C32 -54 36 6 22 56H-22C-36 6 -32 -54 0 -86Z", CREAM)
    b += path("M0 -86C32 -54 36 6 22 56H4C16 6 14 -54 0 -86Z", SAND)
    b += path("M0 -86C14 -72 22 -55 26 -37H-26C-22 -55 -14 -72 0 -86Z", RED)
    b += circle(0, -8, 15, NAVY) + circle(0, -8, 15, "none", RED, 5) + path("M-6 -12q3 -5 8 -4", "none", CREAM, 3)
    b += path("M0 28V58", "none", RED, 8)
    o += group(b, "translate(122 322) rotate(33) scale(1.05)")
    return o


def s04():
    """Lucky cat: one paw calling money in, one eye winking."""
    o = rect(0, 0, W, H, TEAL)
    for j in range(8):
        for i in range(6):
            x, y = i * 76 + (38 if j % 2 else 0), j * 74
            o += path(f"M{x} {y - 15}L{x + 15} {y}L{x} {y + 15}L{x - 15} {y}Z", "#1A5D5A")
    white, shade = "#FBF3E2", SAND
    o += "<g transform='translate(0 -6)'>"
    # body
    o += path("M88 540C58 400 92 296 184 296C276 296 306 400 280 540Z", white)
    o += "<clipPath id='b'><path d='M88 540C58 400 92 296 184 296C276 296 306 400 280 540Z'/></clipPath>"
    o += path("M330 540V300L256 330C268 400 262 470 236 540Z", shade, extra="clip-path='url(#b)'")
    # raised arm
    o += path("M244 352C300 344 330 280 326 196H272C276 250 262 286 226 300Z", white)
    o += path("M326 196C330 280 300 344 244 352L252 336C292 318 310 262 308 196Z", shade)
    o += f"<rect x='262' y='136' width='76' height='82' rx='37' fill='{white}'/>"
    o += path("M285 146v21 M301 143v23 M317 146v21", "none", INK, 5)
    o += rect(268, 212, 64, 15, RED, 7)
    # ears, head
    o += path("M70 214L74 118Q76 106 88 112L142 152Z", white) + path("M84 172L87 131L120 156Z", CORAL)
    o += path("M250 214L254 118Q252 106 240 112L186 152Z", INK) + path("M240 172L241 131L208 156Z", CORAL)
    o += "<clipPath id='h'>" + ellipse(164, 220, 108, 84, "#000") + "</clipPath>"
    o += "<g clip-path='url(#h)'>" + rect(40, 120, 260, 200, white)
    o += circle(262, 146, 62, INK) + "</g>" + path("M203 142Q232 150 248 167", "none", INK, 3)
    o += path("M92 212q18 -20 36 0", "none", INK, 8)
    o += ellipse(212, 212, 14, 18, GOLD) + ellipse(212, 212, 7, 15, INK) + circle(215, 205, 3.5, white)
    o += path("M153 232h22l-11 12Z", RED, RED, 5)
    o += path("M164 246v8 M140 252q4 16 24 4q20 12 24 -4", "none", INK, 6)
    o += circle(96, 246, 14, CORAL) + circle(236, 250, 13, CORAL)
    o += path("M44 226l28 5 M44 254l28 -3 M284 254l-26 -2", "none", INK, 4)
    # collar and coin
    o += path("M98 296Q164 326 238 294", "none", RED, 17)
    o += circle(166, 314, 14, GOLD) + circle(166, 317, 4, INK) + path("M155 310h22", "none", OCHRE, 3.5)
    o += coin(156, 380, 47, depth=7)
    o += ellipse(106, 388, 25, 28, white, 14) + path("M110 378l13 3 M109 391l14 0", "none", INK, 5) + "</g>"
    return o


def koi(phase, cx, cy, r, base, patch, blobs, uid, fin):
    n, span = 60, 134
    sp = [pol(cx, cy, r, phase + span * i / (n - 1)) for i in range(n)]   # head at t=1

    def wid(t):
        if t > .84:
            return 25 * math.sqrt(max(0, 1 - ((t - .84) / .16) ** 2)) ** .9 + .3
        return 5 + 20 * math.sin(min(1, t / .8) * math.pi / 2) ** 1.25
    d, L, R = ribbon(sp, wid)
    ang = lambda t: phase + span * t + 90
    o = ""
    # tail: two swept lobes
    x, y = sp[2]
    tail = "M0 -5C-22 -10 -46 -34 -66 -30C-58 -16 -52 -8 -42 0C-54 10 -58 22 -60 34C-40 34 -20 12 0 5Z"
    o += group(path(tail, fin), f"translate({x:.1f} {y:.1f}) rotate({ang(0):.1f})")
    for t, s, k in [(.68, 1, 1), (.68, -1, 1), (.36, 1, .6), (.36, -1, .6)]:
        i = int(t * (n - 1))
        px, py = sp[i]
        f = "M8 0C4 26 -14 46 -40 50C-38 34 -30 14 -14 0Z"
        o += group(path(f, fin), f"translate({px:.1f} {py:.1f}) rotate({ang(t):.1f}) scale({k} {s * k}) translate(0 {13 if k == 1 else 18})")
    o += path(d, base)
    o += f"<clipPath id='{uid}'><path d='{d}'/></clipPath><g clip-path='url(#{uid})'>"
    for t, off, rx, ry in blobs:
        i = int(t * (n - 1))
        a = phase + span * t
        px, py = pol(cx, cy, r + off, a)
        o += f"<g transform='translate({px:.1f} {py:.1f}) rotate({a + 90:.1f})'><ellipse rx='{rx}' ry='{ry}' fill='{patch}'/></g>"
    o += "</g>"
    o += path(poly(sp[20:38]), "none", fin, 5)
    for s in (1, -1):
        ex, ey = pol(cx, cy, r + s * 15, phase + span * .9)
        o += circle(ex, ey, 4.2, INK)
        ex, ey = pol(cx, cy, r + s * 7, phase + span * .985)
        o += group(path(f"M0 0q7 {-2 * s} 10 {-8 * s}", "none", fin, 3.5), f"translate({ex:.1f} {ey:.1f}) rotate({ang(1):.1f})")
    return o


def pad(cx, cy, r, notch, c, v):
    o = path(poly([(cx, cy)] + [pol(cx, cy, r, notch + 16 + i * 328 / 40) for i in range(41)]) + "Z", c)
    for i in range(7):
        a = notch + 45 + i * 45
        o += path(poly([pol(cx, cy, r * .18, a), pol(cx, cy, r * .78, a)]), "none", v, 4)
    return o


def s05():
    """Two koi circling the coin like yin and yang."""
    cx, cy = 190, 264
    o = rect(0, 0, W, H, PINE)
    for r in (318, 262, 206, 150):
        o += circle(cx, cy, r, "none", "#175053", 7)
    o += pad(28, 52, 74, 40, TEAL, "#175653") + pad(352, 470, 88, 215, TEAL, "#175653") + pad(338, 30, 44, 120, "#2B8077", TEAL)
    o += pad(40, 486, 52, 300, "#2B8077", TEAL)
    for a, L, c in [(-90, 34, CREAM), (-150, 30, CORAL), (-30, 30, CORAL), (-122, 34, "#F7A78B"), (-58, 34, "#F7A78B")]:
        x, y = 334, 462
        o += group(path(f"M0 8C-14 -8 -10 {-L} 0 {-L - 10}C10 {-L} 14 -8 0 8Z", c), f"translate({x} {y}) rotate({a + 90})")
    o += circle(334, 460, 8, GOLD)
    o += circle(cx, cy, 47, "#175053") + coin(cx, cy, 40)
    o += koi(196, cx, cy, 104, "#FFF6E4", RED, [(.93, 2, 17, 12), (.62, 9, 24, 18), (.34, -8, 19, 13), (.12, 3, 10, 9)], "k1", SAND)
    o += koi(16, cx, cy, 104, GOLD, INK, [(.76, -14, 15, 12), (.5, 11, 21, 12), (.26, -8, 13, 9)], "k2", PALE)
    return o


GENESIS = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def s06():
    """Hash of block 0 on an 8 x 8 board; the zeros that were mined become coins."""
    o = rect(0, 0, W, H, INK)
    c, x0, y0 = 41, 26, 98
    lead = len(GENESIS) - len(GENESIS.lstrip("0"))
    for j in range(-3, 11):
        for i in range(-1, 9):
            if (i + j) % 2 == 0:
                o += rect(x0 + i * c, y0 + j * c, c, c, "#211D27")
    mono = "font-family='Menlo' font-weight='700'"
    for n, ch in enumerate(GENESIS):
        x, y = x0 + (n % 8 + .5) * c, y0 + (n // 8 + .5) * c
        if n < lead:
            o += circle(x, y + 2, 17.5, OCHRE) + circle(x, y, 17.5, GOLD) + circle(x, y, 14, "none", PALE, 2.5) + rect(x - 6.5, y - 6.5, 13, 13, INK, 1)
        else:
            o += text(ch, x, y + 11, 30, CREAM if ch.isdigit() else CORAL, mono)
    return o


# Dark flats sit in the middle of an RGB565 step, so JPEG rounding cannot push them over it.
BLACK = "#040204"


def s07():
    """Before dawn: a range that only prints higher highs; the forest is candlesticks."""
    sx, sy = 238, 196
    o = rect(0, 0, W, H, BLACK)
    glow = [(236, "#0C0614"), (194, "#140E24"), (156, "#241A2C"), (124, "#44222C"), (94, "#7C3624")]
    for r, c in glow:
        o += circle(sx, sy, r, c)
    for x, y, r in [(150, 34, 4), (42, 108, 5), (212, 58, 3.5), (334, 40, 5), (92, 160, 4), (28, 214, 3.5), (278, 24, 3.5)]:
        o += path(f"M{x} {y - r * 1.7}L{x + r * .6} {y - r * .6}L{x + r * 1.7} {y}L{x + r * .6} {y + r * .6}L{x} {y + r * 1.7}"
                  f"L{x - r * .6} {y + r * .6}L{x - r * 1.7} {y}L{x - r * .6} {y - r * .6}Z", SAND)
    o += circle(sx, sy, 62, GOLD) + circle(sx, sy, 52, "none", PALE, 4)
    # two far ridges, lit in steps by the sun behind them
    ridges = [("M-9 322L40 280L76 306L128 246L166 278L208 236L262 284L330 226L389 276V520H-9Z", ["#1C121C", "#3C1E24", "#6C2E24", "#A44A24"]),
              ("M-9 366L36 330L72 356L122 298L160 330L200 284L246 318L318 262L389 312V520H-9Z", ["#140E14", "#2C161C", "#4C221C", "#74321C"])]
    for n, (d, tones) in enumerate(ridges):
        o += f"<clipPath id='r{n}'><path d='{d}'/></clipPath><g clip-path='url(#r{n})'>" + rect(0, 0, W, H, tones[0])
        for r, c in zip((178, 138, 98), tones[1:]):
            o += circle(sx, sy, r, c)
        o += "</g>"
    pts = [(-10, 412), (44, 360), (76, 386), (128, 318), (162, 350), (216, 272), (246, 302), (302, 204), (392, 318)]
    o += path(poly(pts) + "L392 530L-10 530Z", "#0C1224")
    for (px, py), (qx, qy) in zip(pts[1::2], pts[2::2]):
        dx, h = qx - px, qy - py
        o += path(poly([(px, py), (qx, qy), (qx + 3, qy + h * .5), (px + dx * .6, qy + h * 1.3)]) + "Z", "#1C2E54")
    o += path(poly(pts), "none", CREAM, 7)
    for q in pts[1:-1:2]:
        o += circle(*q, 8, RED if q[0] == 302 else CREAM, CREAM, 4)
    # candlestick forest, rooted in a hill that runs into the black case
    for i, h in enumerate([28, 24, 44, 36, 60, 50, 76, 64, 96, 118]):
        x, top = 28 + i * 36, 466 - h - i * 5
        col = "#E4402C" if i % 2 == 0 or i == 9 else "#44AE9C"
        o += rect(x - 2, top - 16, 4, 504 - top, col) + rect(x - 10, top, 20, h, col, 2)
    o += path("M0 484Q100 462 200 474T380 446V520H0Z", BLACK)
    return o


def s09():
    """A whale's tail over golden seigaiha waves."""
    o = rect(0, 0, W, H, "#D94A33")
    o += circle(190, 218, 118, GOLD) + circle(190, 218, 107, "none", PALE, 4)
    o += path("M-10 196h84 M-10 216h46 M392 150h-74 M392 170h-40 M-10 118h50 M392 262h-52", "none", "#C23B26", 7)

    def scale(x, y, r, first=GOLD):
        s = ""
        for k, c in [(1, INK), (.93, first), (.72, INK), (.65, CREAM), (.44, INK), (.37, first), (.17, INK)]:
            s += circle(x, y, r * k, c)
        return s

    def row(j, y):
        r = 57
        return "".join(scale(i * 2 * r - (r if j % 2 else 0) + 19, y, r) for i in range(5))
    tail = ("M190 420C158 420 150 372 166 330C174 300 172 276 152 252C132 232 96 230 58 190C50 178 44 158 46 138"
            "C78 164 112 158 146 172C168 182 184 196 190 214C196 196 212 182 234 172C268 158 302 164 334 138"
            "C336 158 330 178 322 190C284 230 248 232 228 252C208 276 206 300 214 330C230 372 222 420 190 420Z")
    o += row(0, 382)
    o += path(tail, NAVY)
    o += path("M190 236C196 210 214 194 236 186C268 176 300 178 324 158C322 170 318 180 312 186C278 220 240 222 220 246C206 264 200 292 204 330"
              "C214 372 210 420 190 420Z", "#24406B")
    o += path("M176 300q14 7 28 0 M174 322q16 7 32 0", "none", CREAM, 4)
    for x, y, r in [(136, 300, 9), (112, 286, 6), (146, 274, 5), (246, 296, 8), (268, 270, 6), (276, 300, 10), (88, 308, 7), (304, 288, 5), (62, 290, 5)]:
        o += circle(x, y, r, CREAM)
    for j, y in enumerate((412, 442, 472, 502, 532, 562), 1):
        o += row(j, y)
    return o


def s10():
    """Steady: moonlit enso on black, three stones, and the coin that does not fall."""
    random.seed(21)
    o = rect(0, 0, W, H, BLACK)
    cx, cy = 184, 262
    # light comes from the coin and dies out in flat steps before the bezel
    for x, y, r, c in [(cx + 4, cy, 172, "#0C0A0C"), (cx + 4, cy - 4, 128, "#140E0C"), (190, 206, 88, "#1C120C"), (190, 194, 60, "#2C1E14")]:
        o += circle(x, y, r, c)
    # still water under it, a few flat strokes with the coin's glint
    for x, y, w, h, c in [(96, 450, 40, 4, "#2C2224"), (290, 457, 36, 4, "#2C2224"), (68, 480, 32, 4, "#241A1C"), (308, 486, 34, 4, "#241A1C"),
                          (112, 507, 26, 3.5, "#1C1614"), (264, 510, 24, 3.5, "#1C1614"),
                          (190, 440, 46, 4, "#946A24"), (190, 508, 26, 3.5, "#6C4A1C")]:
        o += path(f"M{x - w} {y}C{x - w * .6} {y - h * 1.3} {x + w * .6} {y - h * 1.3} {x + w} {y}C{x + w * .6} {y + h * 1.3} {x - w * .6} {y + h * 1.3} {x - w} {y}Z", c)

    # enso: a loaded brush that runs dry
    def hair(f, a0, a1, t0, t1, width):
        r, pts = 123 + 28 * f, []
        for k in range(60):
            t = t0 + (t1 - t0) * k / 59
            sq = 1 - .13 * t + .05 * math.sin(t * 5)
            rr = 137 + (r - 137) * sq * (1.12 - .5 * t) + 5 * math.sin(t * 6.1 + .4)
            pts.append(pol(cx, cy, rr, a0 + (a1 - a0) * t))
        return ribbon(pts, width)[0]
    n = 30
    for i in range(n):
        f = i / (n - 1)
        edge = abs(f - .5) * 2
        a0 = -62 + 9 * edge + random.uniform(-1.5, 1.5)
        a1 = a0 + 318 - 70 * random.random() ** 1.5 - 18 * edge
        o += path(hair(f, a0, a1, 0, 1, lambda t: 1.6 * min(1, .25 + t * 16) * (1 - t ** 5) + .3), "#D4C298")
    # where the bristles skipped: short tapering streaks, more of them as the ink runs out
    for f, t0, t1, w in [(.2, .03, .2, 1.1), (.72, .02, .13, 1.2), (.5, .05, .11, 1), (.85, .3, .44, 1.1), (.35, .4, .62, 1.2), (.66, .5, .78, 1.4),
                         (.18, .58, .8, 1.2), (.5, .62, .95, 1.6), (.82, .66, .92, 1.5), (.33, .74, .97, 1.5)]:
        o += path(hair(f, -60, 256, t0, t1, lambda t: w * math.sin(math.pi * t) + .1), "#140E0C")
    # stones: flat body, top face lit by the coin
    stones = [("M118 352C112 330 146 318 190 318C236 318 268 328 264 350C262 366 226 372 190 372C152 372 122 368 118 352Z", "#443E3C", "#6C6460"),
              ("M138 300C134 280 160 272 194 272C228 272 248 282 244 300C240 316 218 320 190 320C162 320 142 316 138 300Z", "#6C645C", "#9C9284"),
              ("M158 254C156 240 172 234 190 234C212 234 226 242 222 256C218 270 206 274 188 274C172 274 160 268 158 254Z", "#544C44", "#847868")]
    o += "<g transform='translate(25 32) scale(.87)'>"
    for i, (d, body, lit) in enumerate(stones):
        o += f"<clipPath id='s{i}'><path d='{d}'/></clipPath>" + path(d, body)
        o += f"<g clip-path='url(#s{i})'>" + group(path(d, lit), f"translate({-5 + i} {-15 + i * 2})") + "</g>"
    o += coin(190, 191, 43, face="#FFC234", rim="#E0962A") + "</g>"
    # the owner's seal; Songti Bold, because Black clogs a character this dense at 58 px
    o += rect(299, 369, 58, 58, RED, 7) + text("梁", 328, 413, 49, CREAM, "font-family='Songti SC' font-weight='700'",
                                               extra=f"stroke='{CREAM}' stroke-width='.6' stroke-linejoin='round'")
    return o


SCENES = {1: s01, 2: s02, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 9: s09, 10: s10}
