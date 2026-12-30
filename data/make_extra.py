"""Render the extra resumes p30 to p35 (extra/*.typ) to images. Run: uv run --group data python data/make_extra.py

The fixed sizes and seed give the same files on every run. A resume that no longer fits its page fails to compile.
"""

import io
import random
from pathlib import Path

import typst
from PIL import Image, ImageDraw, ImageFilter

DATA = Path(__file__).parent
OUT = DATA / "resumes_extra"
# id: (width in pixels, JPEG quality or None for PNG)
PLAN = {"p30": (650, 72), "p31": (980, 70), "p32": (760, 60), "p33": (1000, 75), "p34": (1100, None), "p35": (1100, None)}
SCRIBBLE = (0.05, 0.196, 0.215, 0.212)  # the phone number of p33: left, top, right, bottom as shares of the page


def render(pid: str, width: int) -> Image.Image:
    """The page, drawn at twice the size and scaled down."""
    page = Image.open(io.BytesIO(typst.compile(DATA / f"extra/{pid}.typ", format="png", ppi=200))).convert("RGB")
    return page.resize((width, round(page.height * width / page.width)), Image.Resampling.LANCZOS)


def scribble(img: Image.Image) -> None:
    rng = random.Random(33)
    left, top, right, bottom = (round(v * n) for v, n in zip(SCRIBBLE, (*img.size, *img.size)))
    draw = ImageDraw.Draw(img)
    draw.rectangle((left + 4, top + 4, right - 4, bottom - 4), fill=(190, 30, 45))
    points = [(x, rng.randint(top - 3, top + 4) if i % 2 else rng.randint(bottom - 4, bottom + 3))
              for i, x in enumerate(range(left, right, 4))]
    draw.line(points, fill=(205, 38, 52), width=5, joint="curve")


def screenshot(page: Image.Image) -> Image.Image:
    """The page as a phone shows it: full width, blurred by scaling, black above and below."""
    page = page.resize((945, round(page.height * 945 / page.width)), Image.Resampling.BILINEAR)
    screen = Image.new("RGB", (945, 2048))
    screen.paste(page, (0, (2048 - page.height) // 2))
    return screen


def main() -> None:
    for pid, (width, quality) in PLAN.items():
        img = render(pid, width)
        if pid == "p32":
            img = screenshot(img)
        if pid == "p33":
            scribble(img)
        if quality:
            img.filter(ImageFilter.GaussianBlur(0.3)).save(OUT / f"{pid}.jpg", quality=quality)
        else:
            img.save(OUT / f"{pid}.png", optimize=True)
        print(pid, img.size)


if __name__ == "__main__":
    main()
