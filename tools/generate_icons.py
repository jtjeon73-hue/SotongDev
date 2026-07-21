"""Generate SotongDev brand PNG icons."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]

NAVY = (11, 29, 54)
BLUE = (30, 111, 255)
TEAL = (20, 184, 166)
PURPLE = (124, 58, 237)
WHITE = (255, 255, 255)


def _rounded_rect(draw: ImageDraw.ImageDraw, box, radius: float, fill):
    x0, y0, x1, y1 = box
    r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
    draw.rounded_rectangle(box, radius=r, fill=fill)


def _line(draw, p1, p2, width, fill):
    draw.line([p1, p2], fill=fill, width=max(1, int(round(width))))


def _node(draw, center, radius, fill):
    x, y = center
    r = max(1, int(round(radius)))
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def draw_sotong_icon(size: int, *, maskable: bool = False) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad_frac = 0.20 if maskable else 0.06
    pad = size * pad_frac
    inner = size - 2 * pad

    def tx(u: float) -> float:
        return pad + inner * (u / 512.0)

    def ty(v: float) -> float:
        return pad + inner * (v / 512.0)

    def sw(base: float) -> int:
        return max(1, int(round(base * inner / 512.0)))

    if maskable:
        draw.rectangle((0, 0, size, size), fill=NAVY)
    else:
        _rounded_rect(draw, (tx(16), ty(16), tx(496), ty(496)), tx(112) - tx(16), NAVY)
        draw.rounded_rectangle(
            (tx(24), ty(24), tx(488), ty(488)),
            radius=tx(96) - tx(24),
            outline=(BLUE[0], BLUE[1], BLUE[2], 90),
            width=max(1, sw(4)),
        )

    show_circuit = size >= 40

    if show_circuit:
        lw = sw(6)
        _line(draw, (tx(340), ty(118)), (tx(392), ty(118)), lw, TEAL)
        _line(draw, (tx(392), ty(118)), (tx(420), ty(146)), lw, TEAL)
        lw2 = sw(5)
        _line(draw, (tx(356), ty(168)), (tx(408), ty(168)), lw2, PURPLE)
        _line(draw, (tx(408), ty(168)), (tx(430), ty(190)), lw2, PURPLE)
        _line(draw, (tx(430), ty(190)), (tx(430), ty(230)), lw2, PURPLE)
        if size >= 64:
            _line(draw, (tx(118), ty(394)), (tx(168), ty(394)), sw(5), TEAL)
            _line(draw, (tx(168), ty(394)), (tx(196), ty(366)), sw(5), TEAL)

        _node(draw, (tx(340), ty(118)), sw(14), TEAL)
        _node(draw, (tx(420), ty(146)), sw(11), PURPLE)
        _node(draw, (tx(430), ty(230)), sw(12), TEAL)
        if size >= 64:
            _node(draw, (tx(118), ty(394)), sw(10), PURPLE)
            _node(draw, (tx(196), ty(366)), sw(9), TEAL)

        if size >= 48:
            _node(draw, (tx(378), ty(142)), sw(18), (255, 255, 255, 64))
            _node(draw, (tx(378), ty(142)), sw(8), WHITE)

    bw = sw(22 if size >= 48 else 28)
    _line(draw, (tx(168), ty(256)), (tx(128), ty(256)), bw, BLUE)
    _line(draw, (tx(128), ty(256)), (tx(128), ty(196)), bw, BLUE)
    _line(draw, (tx(128), ty(256)), (tx(128), ty(316)), bw, BLUE)
    _line(draw, (tx(248), ty(196)), (tx(264), ty(316)), bw, BLUE)
    _line(draw, (tx(344), ty(256)), (tx(384), ty(256)), bw, BLUE)
    _line(draw, (tx(384), ty(256)), (tx(384), ty(196)), bw, BLUE)
    _line(draw, (tx(384), ty(256)), (tx(384), ty(316)), bw, BLUE)

    if size >= 48:
        _line(draw, (tx(256), ty(220)), (tx(256), ty(292)), sw(8), (255, 255, 255, 115))

    return img


def save_png(path: Path, size: int, *, maskable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    icon = draw_sotong_icon(size, maskable=maskable)
    if maskable:
        rgb = Image.new("RGB", icon.size, NAVY)
        rgb.paste(icon, mask=icon.split()[3])
        rgb.save(path, format="PNG", optimize=True)
    else:
        icon.save(path, format="PNG", optimize=True)


def main() -> None:
    outputs = [
        (ROOT / "web" / "favicon.png", 32, False),
        (ROOT / "assets" / "icons" / "favicon-32.png", 32, False),
        (ROOT / "web" / "icons" / "Icon-32.png", 32, False),
        (ROOT / "web" / "icons" / "Icon-48.png", 48, False),
        (ROOT / "web" / "icons" / "Icon-64.png", 64, False),
        (ROOT / "web" / "icons" / "Icon-192.png", 192, False),
        (ROOT / "web" / "icons" / "Icon-512.png", 512, False),
        (ROOT / "web" / "icons" / "Icon-maskable-192.png", 192, True),
        (ROOT / "web" / "icons" / "Icon-maskable-512.png", 512, True),
        (ROOT / "web" / "apple-touch-icon.png", 180, False),
        (ROOT / "assets" / "icons" / "logo-192.png", 192, False),
        (ROOT / "assets" / "icons" / "logo-512.png", 512, False),
    ]
    for path, size, maskable in outputs:
        save_png(path, size, maskable=maskable)
        rel = path.relative_to(ROOT)
        print("Wrote", rel, size)


if __name__ == "__main__":
    main()