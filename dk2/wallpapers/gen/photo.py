#!/usr/bin/env python3
"""Fit a picture to the screen:  .venv/bin/python dk2/wallpapers/gen/photo.py picture 05.jpg [0..1]

Crops to 380x520. No grain is needed against bands on the RGB565 panel, the
firmware dithers. The last argument places the crop: 0 keeps the top (default), 1 the
bottom. Needs Pillow."""
import io
import sys
from pathlib import Path
from PIL import Image

W, H, MAX = 380, 520, 76_000


def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    w, h = im.size
    cw, ch = min(w, round(h * W / H)), min(h, round(w * H / W))
    x = (w - cw) // 2
    y = round((h - ch) * (float(sys.argv[3]) if len(sys.argv) > 3 else 0))
    im = im.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS)
    for q in range(90, 40, -1):
        b = io.BytesIO()
        im.save(b, "JPEG", quality=q, subsampling="4:2:0", progressive=False, optimize=True)
        if b.tell() <= MAX:
            break
    out = Path(__file__).resolve().parent.parent / sys.argv[2]
    out.write_bytes(b.getvalue())
    print(out.name, f"q={q}", b.tell())


if __name__ == "__main__":
    main()
