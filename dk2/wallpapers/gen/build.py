#!/usr/bin/env python3
"""Regenerate all wallpapers:  .venv/bin/python dk2/wallpapers/gen/build.py [workdir]

Needs Pillow, Google Chrome and the macOS fonts Songti SC, PingFang SC, Menlo.
Chrome runs headless with a throwaway profile inside workdir. If the
shell itself is sandboxed Chrome cannot nest its own; then set CHROME_ARGS=--no-sandbox."""
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import pixel  # noqa: E402
from lib import H, W  # noqa: E402
from scenes import SCENES  # noqa: E402

OUT = HERE.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MAX_ONE, MAX_ALL, SS = 40_000, 335_000, 3
NAMES = [("新年快乐", "Happy New Year"), ("越来越有钱", "Getting Richer"), ("登月", "To the Moon"),
         ("招财猫", "Lucky Cat"), ("锦鲤", "Lucky Koi"), ("创世块", "Genesis Block"), ("金山日出", "Gold Sunrise"),
         ("像素金库", "Pixel Vault"), ("金浪巨鲸", "Golden Whale"), ("梁", "Liang")]


def render(work):
    """All SVG scenes go on one page, so Chrome starts only once."""
    cells = "".join(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' "
                    f"style='position:absolute;left:{((n - 1) % 5) * W}px;top:{((n - 1) // 5) * H}px;overflow:hidden'>{f()}</svg>"
                    for n, f in SCENES.items())
    # ids are unique per scene except clip paths, which each scene names itself
    (work / "all.html").write_text(f"<!doctype html><html lang='zh-Hans'><meta charset='utf-8'><body style='margin:0'>{cells}</body></html>")
    shot = work / "all.png"
    shot.unlink(missing_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", *os.environ.get("CHROME_ARGS", "").split(),
                    f"--user-data-dir={work / 'chrome'}", f"--window-size={W * 5},{H * 2}",
                    f"--force-device-scale-factor={SS}", f"--screenshot={shot}", (work / "all.html").as_uri()],
                   check=True, timeout=55, stderr=subprocess.DEVNULL)
    big = Image.open(shot).convert("RGB")
    assert big.size == (W * 5 * SS, H * 2 * SS), big.size
    pics = {}
    for n in SCENES:
        x, y = ((n - 1) % 5) * W * SS, ((n - 1) // 5) * H * SS
        pics[n] = big.crop((x, y, x + W * SS, y + H * SS)).resize((W, H), Image.LANCZOS)
    pics[8] = pixel.draw()
    return pics


def encode(im, limit):
    for q in range(94, 40, -1):
        b = io.BytesIO()
        im.save(b, "JPEG", quality=q, subsampling="4:2:0", progressive=False, optimize=True)
        if b.tell() <= limit:
            return b.getvalue(), q
    raise SystemExit("image too busy")


def rgb565(im):
    """What the panel can show, for the mock-up only."""
    def cut(bits):
        return lambda v: (v >> (8 - bits)) * 255 // ((1 << bits) - 1)
    return Image.merge("RGB", [ch.point(cut(n)) for ch, n in zip(im.split(), (5, 6, 5))])


def main():
    work = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
    work.mkdir(parents=True, exist_ok=True)
    pics = render(work)
    total = 0
    sheet, mock = (Image.new("RGB", (W * 5, H * 2)) for _ in range(2))
    for n in range(1, 11):
        data, q = encode(pics[n], min(MAX_ONE, 39_500))
        (OUT / f"{n:02d}.jpg").write_bytes(data)
        total += len(data)
        im = Image.open(OUT / f"{n:02d}.jpg").convert("RGB")
        at = (((n - 1) % 5) * W, ((n - 1) // 5) * H)
        sheet.paste(im, at)
        im = rgb565(im)
        d = ImageDraw.Draw(im, "RGBA")               # what the firmware draws on top
        d.rounded_rectangle((14, 28, 120, 68), 20, (0, 0, 0, 150))
        d.rounded_rectangle((140, 454, 240, 496), 21, (0, 0, 0, 150))
        mock.paste(im, at)
        print(f"{n:02d}.jpg q={q} {len(data)}")
    print("total", total)
    assert total <= MAX_ALL
    sheet.save(work / "sheet.png")
    mock.save(work / "mock.png")
    (OUT / "names.json").write_text(json.dumps(
        [{"file": f"{i:02d}.jpg", "zh": z, "en": e} for i, (z, e) in enumerate(NAMES, 1)], ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
