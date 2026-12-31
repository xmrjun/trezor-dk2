"""The drawn wallpapers 02, 04 and 10 as SVG. The others are pictures.
The thread through them: one gold disc, playing a different part each time."""
import math
import random
from lib import *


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


BLACK = "#040204"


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


SCENES = {2: s02, 4: s04, 10: s10}
