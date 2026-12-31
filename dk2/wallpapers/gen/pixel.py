"""Scene 08: true pixel art, one cell = 8 px, drawn cell by cell with no smoothing."""
from PIL import Image

C = 8
GW, GH = 48, 65          # 380 / 8 = 47.5, the last column is cut in half

PAL = {"K": "#17141A", "n": "#1B2440", "N": "#26345A", "m": "#141B31",
       "S": "#8E9BB3", "s": "#5E6C8A", "h": "#C9D2E0", "d": "#3C4866",
       "Y": "#F4B62C", "y": "#D4881B", "b": "#94500F", "P": "#FFDC82", "W": "#F6EAD2",
       "G": "#4FA46A", "g": "#2F7A55", "D": "#17493F", "L": "#8FCB7A", "R": "#D7301F"}

TOAD = ["...DDDD...",
        "..DLLLLD..",
        ".DLWWWLGDD",
        ".DLWKKLGGG",
        ".DLWKKLGGG",
        ".DGLLLGGGG",
        "DGGGGGGGGG",
        "DGLGGGGGGG",
        "DGGGKKKKKK",
        "DgGKRRRRRR",
        ".DgGKKKKKK",
        ".DDggGLLLL",
        "DGGDgLLLLL",
        "DGGGDgLLLL",
        "DGKGKDDDDD"]

COIN = ["..yyy..", ".yPYYy.", "yPYyYYy", "yYYyYYy", "yYYyYYy", ".yYYYy.", "..yyy.."]


def draw():
    g = [["n"] * GW for _ in range(GH)]

    def put(x, y, c):
        if 0 <= x < GW and 0 <= y < GH and c != ".":
            g[y][x] = c

    for y in range(GH):                       # brick wall
        for x in range(GW):
            if y % 4 == 3 or (x + (4 if (y // 4) % 2 else 0)) % 8 == 7:
                put(x, y, "m")
    cy = 32
    for y in range(GH):                       # steel ring and dark vault
        for x in range(GW):
            r = ((x - 23) ** 2 + (y - cy) ** 2) ** .5
            lit = (x - 23) + (y - cy) < 0
            if r < 19.6:
                put(x, y, "K")
            if r < 18.6:
                put(x, y, "S" if lit else "s")
            if 17.6 < r < 18.6 and lit:
                put(x, y, "h")
            if r < 14.2:
                put(x, y, "d")
            if r < 13.4:
                put(x, y, "K")
    for bx, by in [(23, 15), (11, 20), (34, 20), (6, 31), (39, 31)]:   # bolts
        for q, c in enumerate("hdKK"):
            put(bx + q % 2, by + q // 2, c)
    for x in range(GW):                       # floor
        for y in range(54, GH):
            put(x, y, "K" if y == 54 else "N" if y == 55 else "n" if (x + y) % 12 else "m")
    for k in range(6):                        # gold bars, 4 x 2 cells each, stacked and staggered
        n = 5 + k
        for i in range(n):
            for j, row in enumerate(("PYYy", "Yyyb")):
                for q, c in enumerate(row):
                    put(24 - 2 * n + 4 * i + q, 42 + 2 * k + j, c)
    for x, y in [(3, 57), (40, 58), (10, 60)]:
        for j, row in enumerate(("PYYy", "Yyyb")):
            for q, c in enumerate(row):
                put(x + q, y + j, c)
    tx, ty = 14, 27                           # money toad, mirrored round column 23
    for j, row in enumerate(TOAD):
        for i, c in enumerate(row):
            put(tx + i, ty + j, c)
            put(46 - tx - i, ty + j, c)
    for j, row in enumerate(COIN):
        for i, c in enumerate(row):
            put(20 + i, 34 + j, c)
    for x, y in [(15, 25), (30, 23), (22, 21)]:   # sparkles
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            put(x + dx, y + dy, "W" if dx == dy == 0 else "P")
    im = Image.new("RGB", (GW * C, GH * C))
    for y in range(GH):
        for x in range(GW):
            im.paste(PAL[g[y][x]], (x * C, y * C, x * C + C, y * C + C))
    return im.crop((0, 0, 380, 520))
