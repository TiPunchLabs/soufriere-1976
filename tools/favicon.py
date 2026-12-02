"""Favicons from the TiPunchLabs lime logo (transparent PNG).

argv: [source.png]   default: tools/data/tipunchlabs-lime-512.png (the square master kept in the repo)
- trims the transparent margin, centres the logo on a transparent square, saves the 512 px master;
- favicon.ico (16, 32, 48 px) and favicon-96.png: transparent, the mid-green logo reads on light and dark tabs;
- apple-touch-icon.png (180 px): logo on the site's ivory #f3ecdc, since iOS fills transparency with black.
Run from the repository root.
"""
import sys

from PIL import Image

MASTER = "tools/data/tipunchlabs-lime-512.png"


def square(im: Image.Image, size: int, pad: float) -> Image.Image:
    """Logo trimmed to its alpha box, scaled to fit size with a margin of pad * size, centred on transparency."""
    im = im.convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    inner = round(size * (1 - 2 * pad))
    k = inner / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out


def main() -> None:
    """Write the master and the three icon files."""
    src = Image.open(sys.argv[1] if len(sys.argv) > 1 else MASTER)
    master = square(src, 512, 0.0)
    master.save(MASTER, optimize=True)
    square(master, 96, 0.02).save("favicon-96.png", optimize=True)
    square(master, 48, 0.0).save("favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    touch = Image.new("RGBA", (180, 180), (0xF3, 0xEC, 0xDC, 255))
    touch.alpha_composite(square(master, 180, 0.1))
    touch.convert("RGB").save("apple-touch-icon.png", optimize=True)


if __name__ == "__main__":
    main()
