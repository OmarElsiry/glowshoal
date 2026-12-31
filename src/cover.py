#!/usr/bin/env python3
"""Render Glowshoal's itch.io cover art from the game's own sprite assets."""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SIZE = (1260, 1000)


def sprite(name: str) -> Image.Image:
    return Image.open(ASSETS / name).convert("RGBA")


def fit_cover(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    scale = max(size[0] / im.width, size[1] / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    x, y = (im.width - size[0]) // 2, (im.height - size[1]) // 2
    return im.crop((x, y, x + size[0], y + size[1]))


def place(canvas: Image.Image, im: Image.Image, center: tuple[float, float], size: tuple[int, int], angle: float = 0) -> None:
    im = im.resize(size, Image.Resampling.LANCZOS)
    if angle:
        im = im.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(im, (round(center[0] - im.width / 2), round(center[1] - im.height / 2)))


def glow(canvas: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int) -> None:
    layer = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(layer)
    x, y = center
    d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=(*color, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * .72))
    canvas.alpha_composite(layer)


def render(output: Path) -> None:
    # Deep blue game background with a softly illuminated midwater focal area.
    canvas = fit_cover(sprite("blue0.png"), SIZE)
    canvas = ImageEnhance.Color(canvas).enhance(1.14)
    glow(canvas, (620, 575), 440, (20, 222, 220), 46)
    glow(canvas, (740, 385), 285, (255, 218, 130), 31)

    # Long soft shafts of surface light, fading into the open water.
    rays = Image.new("RGBA", SIZE)
    rd = ImageDraw.Draw(rays)
    for x, spread, opacity in [(260, 90, 21), (450, 130, 26), (755, 105, 24), (1000, 150, 18)]:
        rd.polygon([(x-26, 0), (x+26, 0), (x+spread, 720), (x-spread, 720)], fill=(147, 255, 239, opacity))
    canvas.alpha_composite(rays.filter(ImageFilter.GaussianBlur(30)))

    # A few tiny suspended lights add depth while keeping the thumbnail quiet.
    dust = Image.new("RGBA", SIZE)
    dd = ImageDraw.Draw(dust)
    for x, y, r in [(153, 361, 3), (372, 664, 3), (1037, 508, 4), (1115, 683, 2), (894, 275, 3), (190, 744, 2), (542, 342, 2)]:
        dd.ellipse((x-r, y-r, x+r, y+r), fill=(168, 255, 239, 145))
    canvas.alpha_composite(dust.filter(ImageFilter.GaussianBlur(1.2)))

    # Tall reef columns create a natural frame behind the action.
    place(canvas, sprite("spire0.png"), (48, 635), (157, 560), 0)
    place(canvas, sprite("spire2.png"), (1214, 650), (151, 535), 0)

    # Large expressive hero, angled upward into the light.
    glow(canvas, (650, 578), 280, (255, 179, 59), 40)
    place(canvas, sprite("hero2.png"), (647, 594), (800, 525), 20)

    # A small curved school of turquoise fish follows the hero's wake.
    school = [(208, 505, 15, 108), (269, 425, 18, 111), (364, 383, 8, 111), (470, 375, -3, 109), (571, 390, -11, 100), (659, 414, -12, 95)]
    for x, y, angle, width in school:
        place(canvas, sprite("swimmer1.png"), (x, y), (width, round(width * 128 / 228)), angle)

    # One jellyfish and a bubble-borne fry as readable story accents.
    glow(canvas, (175, 626), 104, (250, 108, 201), 31)
    place(canvas, sprite("jelly0.png"), (171, 620), (172, 201), -7)
    glow(canvas, (1039, 442), 111, (101, 245, 255), 30)
    place(canvas, sprite("bubble.png"), (1045, 442), (162, 162))
    place(canvas, sprite("fry.png"), (1046, 453), (99, 69), -9)

    # Faceted pearls glint around the open sides of the central silhouette.
    for x, y, s in [(1035, 673, 64), (300, 721, 47), (1123, 545, 37)]:
        glow(canvas, (x, y), s, (104, 255, 250), 25)
        place(canvas, sprite("pearl.png"), (x, y), (s, s))

    # Logo placed above the action with a thin halo to hold up at small size.
    logo = sprite("title.png")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    logo.thumbnail((970, 285), Image.Resampling.LANCZOS)
    halo = Image.new("RGBA", SIZE)
    alpha = logo.getchannel("A").filter(ImageFilter.GaussianBlur(13))
    tint = Image.new("RGBA", logo.size, (44, 231, 245, 110))
    tint.putalpha(alpha.point(lambda v: round(v * .5)))
    halo.alpha_composite(tint, ((SIZE[0] - logo.width)//2, 40))
    canvas.alpha_composite(halo)
    canvas.alpha_composite(logo, ((SIZE[0] - logo.width)//2, 40))

    # Foreground reef caps the lower edge and gives the scene a clear depth plane.
    reef = sprite("reef0.png").resize((1260, 217), Image.Resampling.LANCZOS)
    canvas.alpha_composite(reef, (0, 783))
    # Add a subtle darker waterline under the reef for separation.
    shade = Image.new("RGBA", SIZE)
    sd = ImageDraw.Draw(shade)
    sd.rectangle((0, 963, 1260, 1000), fill=(4, 28, 57, 95))
    canvas.alpha_composite(shade)

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, "PNG", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "docs/cover.png",
                        help="destination PNG, defaults to docs/cover.png")
    args = parser.parse_args()
    render(args.output)


if __name__ == "__main__":
    main()
