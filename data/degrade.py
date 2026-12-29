"""Turn a text PDF into a simulated scan (image-only PDF) or a phone photo (JPG/PNG).

The seed decides dpi, skew, shadow, blur, noise and JPEG quality, so a rebuild gives the same files.
"""

import io
import random

import pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter

# seed -> extra effect (seeds are 1000 + the persona number)
ROTATE_90 = {1016}  # p16
CREASE = {1009}  # p09


def _page(page, rng, photo, crease):
    dpi = rng.randint(130 if photo else 100, 150)
    pix = page.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    w, h = img.size
    if crease:
        y = int(h * rng.uniform(0.4, 0.6))
        draw = ImageDraw.Draw(img, "RGBA")
        for i in range(24):
            draw.line([(0, y - i), (w, y - i + 8)], fill=(0, 0, 0, 70 - i * 3 if i < 23 else 0))
            draw.line([(0, y + i + 1), (w, y + i + 9)], fill=(255, 255, 255, max(0, 120 - i * 6)))
    skew = rng.uniform(0.4, 2.5) * rng.choice((-1, 1))
    if photo:
        # paper on a desk, seen slightly off axis
        desk = tuple(rng.randint(60, 120) for _ in range(3))
        pad = int(w * 0.07)
        canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), desk)
        canvas.paste(img, (pad, pad))
        W, H = canvas.size
        j = lambda: rng.uniform(0, pad * 0.6)
        quad = (-j(), -j(), -j(), H + j(), W + j(), H + j(), W + j(), -j())
        img = canvas.transform((W, H), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC, fillcolor=desk)
        img = img.rotate(skew, Image.Resampling.BICUBIC, expand=True, fillcolor=desk)
    else:
        img = img.rotate(skew, Image.Resampling.BICUBIC, expand=True, fillcolor=(245, 244, 240))
    strength = rng.uniform(0.2, 0.4) if photo else rng.uniform(0.05, 0.15)
    # shadow: a light-to-dark ramp in a random direction
    ramp = Image.linear_gradient("L").resize((512, 512)).rotate(rng.uniform(0, 360), Image.Resampling.BICUBIC)
    ramp = ramp.crop((75, 75, 437, 437)).resize(img.size)
    img = ImageChops.multiply(img, ramp.point(lambda v: int(255 - strength * v)).convert("RGB"))
    # sensor noise from the seeded generator, centred on zero
    amp = rng.randint(4, 10)
    noise = Image.frombytes("L", img.size, rng.randbytes(img.width * img.height))
    noise = noise.point(lambda v: v * 2 * amp // 255).convert("RGB")
    img = ImageChops.add(img, noise, offset=-amp)
    img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 0.8)))
    if not photo and rng.random() < 0.5:
        img = img.convert("L")
    return img, dpi


def degrade(pdf, stem, kind, seed):
    """kind: "scan" -> <stem>.pdf; "jpg"/"png"/"photo" -> <stem>.jpg|png. "photo" of 2+ pages -> .pdf."""
    rng = random.Random(seed)
    quality = rng.randint(45, 75)
    with pymupdf.open(pdf) as doc:
        photo = kind != "scan"
        pages = [_page(p, rng, photo, seed in CREASE and p.number == 0) for p in doc]
    if kind != "scan" and len(pages) == 1:
        img = pages[0][0]
        if seed in ROTATE_90:
            img = img.transpose(Image.Transpose.ROTATE_90)
        if kind == "png":
            img.convert("L").save(f"{stem}.png", optimize=True)
        else:
            img.save(f"{stem}.jpg", quality=quality)
        return
    out = pymupdf.open()
    for img, dpi in pages:
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality)
        page = out.new_page(width=img.width * 72 / dpi, height=img.height * 72 / dpi)
        page.insert_image(page.rect, stream=buf.getvalue())
    out.save(f"{stem}.pdf", garbage=4, deflate=True, no_new_id=True)
