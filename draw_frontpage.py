#!/usr/bin/env python3
"""Draw the front page for 29 November 2026 and save it as entry.png.

The picture is a newspaper front page, "THE WORLD TODAY — Sunday,
November 29, 2026", summarising the day's world news in one 1024x1024
image. It is built with Pillow (build-time only; the submitted main.py
is standard library only and just copies the finished image).

Layout, top to bottom:
  * masthead with the paper's name and the date
  * lead story: Taiwan's local elections — the KMT wins 11 of 22
    mayoral races and the nuclear referendum passes with 62%
  * six story cards in two rows of three: the Hormuz tanker blasts,
    the Kuwait drone-debris deaths, the Gaza funerals, Ukraine's
    uncoordinated sea-drone strike, the Kunar school blast, Spain's
    snap election
  * an IN BRIEF band: the Davis Cup final, the Cloud One hack,
    Israel's rotation-government talks
  * an ALSO TODAY strip along the foot of the page

Every drawing step is deterministic: fixed colours, fixed fonts, fixed
coordinates, no timestamps and no randomness, so repeated runs write
identical bytes.

Usage:
    python3 draw_frontpage.py            # writes entry.png next to this file
    python3 draw_frontpage.py --out <path>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_DEFAULT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"

PAPER = (248, 244, 236)      # warm newsprint
INK = (17, 17, 17)           # near-black text
RED = (164, 31, 31)          # kicker red
NAVY = (24, 48, 84)          # foot strip
BLUE = (29, 78, 122)         # icon blue
ORANGE = (214, 110, 20)      # explosion orange
GREY = (96, 96, 90)          # secondary text
RULE = (120, 110, 95)        # thin rule grey
CARD_BG = (255, 253, 247)    # card paper, slightly lighter than the page


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont,
         max_width: int) -> list[str]:
    """Greedy word wrap; returns lines that each fit in max_width."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_lines(draw: ImageDraw.ImageDraw, lines: list[str], x: int, y: int,
               fnt: ImageFont.FreeTypeFont, fill: tuple[int, int, int],
               leading: int) -> int:
    """Draw lines top to bottom; return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw: ImageDraw.ImageDraw, x0: int, y: int, x1: int,
         width: int = 2, fill: tuple[int, int, int] = INK) -> None:
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_masthead(draw: ImageDraw.ImageDraw) -> int:
    """Paper name, date line and double rule. Returns the y below."""
    title = font(SERIF_BOLD, 70)
    draw.text((W // 2, 12), "THE WORLD TODAY", font=title, fill=INK,
              anchor="ma")
    date_f = font(SANS_BOLD, 23)
    draw.text((W // 2, 96), "SUNDAY, NOVEMBER 29, 2026",
              font=date_f, fill=RED, anchor="ma")
    sub = font(SANS, 18)
    draw.text((W // 2, 126), "The day's world news in one page",
              font=sub, fill=GREY, anchor="ma")
    rule(draw, 28, 154, W - 28, 3)
    rule(draw, 28, 160, W - 28, 1)
    return 170


# ---------------------------------------------------------------- icons
# Small pictograms drawn with plain shapes. Each takes the drawing
# context and the top-left corner of a ~64x52 box to fill.

def icon_ballot_big(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Large ballot box with a paper slip, for the lead story."""
    draw.rectangle([x + 30, y + 70, x + 200, y + 160], fill=NAVY)
    draw.rectangle([x + 62, y + 58, x + 168, y + 72], fill=INK)
    draw.polygon([(x + 74, y + 58), (x + 110, y + 6), (x + 152, y + 16),
                  (x + 128, y + 58)], fill=(255, 255, 255), outline=INK)
    draw.line([(x + 90, y + 28), (x + 112, y + 42)], fill=RED, width=5)
    draw.line([(x + 112, y + 42), (x + 132, y + 16)], fill=RED, width=5)
    draw.text((x + 30, y + 166), "11 — 10", font=font(SANS_BOLD, 26),
              fill=RED)


def icon_mine(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Naval mine with spikes, half in the water."""
    import math
    cx, cy = x + 32, y + 22
    for k in range(12):
        a = math.pi * k / 6
        draw.line([(cx + 12 * math.cos(a), cy + 12 * math.sin(a)),
                   (cx + 20 * math.cos(a), cy + 20 * math.sin(a))],
                  fill=INK, width=3)
    draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=INK)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    for wx in (x, x + 22, x + 44):
        draw.line([(wx, y + 48), (wx + 16, y + 48)], fill=BLUE, width=2)


def icon_drone(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.ellipse([x + 20, y + 18, x + 44, y + 34], fill=INK)
    for cx in (x + 8, x + 56):
        draw.ellipse([cx - 9, y + 4, cx + 9, y + 14], outline=INK, width=2)
        draw.line([(cx, y + 14), (cx, y + 26)], fill=INK, width=2)
    draw.line([(x + 20, y + 26), (x + 8, y + 26)], fill=INK, width=2)
    draw.line([(x + 44, y + 26), (x + 56, y + 26)], fill=INK, width=2)
    draw.line([(x + 32, y + 34), (x + 32, y + 46)], fill=INK, width=2)
    draw.ellipse([x + 27, y + 44, x + 37, y + 50], fill=RED)


def icon_cross(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.ellipse([x + 6, y + 2, x + 58, y + 54], fill=(255, 255, 255),
                 outline=RED, width=2)
    draw.rectangle([x + 26, y + 12, x + 38, y + 42], fill=RED)
    draw.rectangle([x + 16, y + 22, x + 48, y + 34], fill=RED)


def icon_seadrone(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Small uncrewed boat on waves, with a burst above it."""
    import math
    cx, cy = x + 32, y + 14
    spikes = []
    for k in range(16):
        a = math.pi * k / 8
        r = 12 if k % 2 == 0 else 6
        spikes.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(spikes, fill=ORANGE)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    draw.polygon([(x + 8, y + 30), (x + 56, y + 30), (x + 50, y + 42),
                  (x + 14, y + 42)], fill=NAVY)
    draw.rectangle([x + 26, y + 22, x + 38, y + 30], fill=INK)
    for wx in (x, x + 22, x + 44):
        draw.line([(wx, y + 48), (wx + 16, y + 48)], fill=BLUE, width=2)


def icon_school_burst(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Schoolhouse with a jagged red-orange explosion burst above its roof."""
    import math
    cx, cy = x + 32, y + 14
    spikes = []
    for k in range(24):
        a = math.pi * k / 12
        r = 16 if k % 2 == 0 else 8
        spikes.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(spikes, fill=ORANGE)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED)
    bx, by = x + 8, y + 26
    draw.rectangle([bx, by, bx + 48, by + 24], fill=NAVY)
    draw.polygon([(bx - 4, by), (bx + 24, by - 10), (bx + 52, by)],
                 fill=RED)
    draw.rectangle([bx + 20, by + 12, bx + 28, by + 24], fill=PAPER)


def icon_ballot(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    draw.rectangle([x + 8, y + 24, x + 56, y + 50], fill=NAVY)
    draw.rectangle([x + 20, y + 20, x + 44, y + 26], fill=INK)
    draw.polygon([(x + 24, y + 20), (x + 34, y + 2), (x + 46, y + 6),
                  (x + 38, y + 20)], fill=(255, 255, 255), outline=INK)
    draw.line([(x + 28, y + 12), (x + 36, y + 16)], fill=RED, width=3)


# ---------------------------------------------------------------- layout

def draw_lead(draw: ImageDraw.ImageDraw, y: int) -> int:
    """Lead story with a large illustration on the right."""
    kicker = font(SANS_BOLD, 20)
    draw.text((28, y), "TAIWAN  •  LOCAL ELECTIONS", font=kicker,
              fill=RED)
    head = font(SERIF_BOLD, 40)
    lines = wrap(draw, "KMT wins 11 of 22; nuclear vote passes",
                 head, 600)
    y = draw_lines(draw, lines, 28, y + 28, head, INK, 46)
    body = font(SANS, 19)
    deck = ("The Kuomintang took 11 of 22 county and city mayoralties to "
            "the DPP's 10. The nuclear-energy referendum passed with 62% "
            "— 7.43 million in favour, 4.56 million against.")
    y = draw_lines(draw, wrap(draw, deck, body, 600), 28, y + 8, body,
                   INK, 24)
    icon_ballot_big(draw, 700, 180)
    return y + 12


def draw_card(img: Image.Image, x: int, y: int, w: int, h: int,
              kicker: str, headline: str, body: str, icon) -> None:
    """One story card: kicker, headline, body, small icon top-right.

    The icon is drawn on its own layer and shrunk to 54x40 so it never
    touches the headline below it.
    """
    draw = ImageDraw.Draw(img)
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=RULE, width=1)
    draw.rectangle([x, y, x + w, y + 4], fill=RED)
    kf = font(SANS_BOLD, 17)
    draw.text((x + 14, y + 14), kicker, font=kf, fill=RED)
    layer = Image.new("RGBA", (96, 72), (0, 0, 0, 0))
    icon(ImageDraw.Draw(layer), 16, 10)
    layer = layer.resize((54, 40), Image.LANCZOS)
    img.paste(layer, (x + w - 66, y + 4), layer)
    hf = font(SERIF_BOLD, 22)
    lines = wrap(draw, headline, hf, w - 28)
    yy = draw_lines(draw, lines, x + 14, y + 46, hf, INK, 26)
    bf = font(SANS, 15)
    draw_lines(draw, wrap(draw, body, bf, w - 28), x + 14, yy + 4, bf,
               INK, 19)


def draw_briefs(draw: ImageDraw.ImageDraw, y: int) -> int:
    """IN BRIEF band: three short items in columns."""
    rule(draw, 28, y, W - 28, 2)
    bf = font(SANS_BOLD, 17)
    draw.text((28, y + 8), "IN BRIEF", font=bf, fill=RED)
    items = [
        ("DAVIS CUP", "Spain beat Britain 2–0 to reach the final, with "
                      "Carlos Alcaraz in action."),
        ("UNITED STATES", "Hackers hit Cloud One, the U.S. Air Force's "
                         "flagship cloud platform, Reuters reports."),
        ("ISRAEL", "Netanyahu backs a rotation deal letting Eisenkot "
                   "serve first as PM; talks stay deadlocked."),
    ]
    tf = font(SANS, 16)
    hf = font(SANS_BOLD, 17)
    col_w = (W - 56) // 3
    for i, (tag, text) in enumerate(items):
        x = 28 + i * col_w
        draw.text((x, y + 32), tag, font=hf, fill=NAVY)
        draw_lines(draw, wrap(draw, text, tf, col_w - 18), x, y + 54, tf,
                   INK, 21)
    return y + 124


def draw_also_today(draw: ImageDraw.ImageDraw, y: int) -> None:
    """Dark ALSO TODAY strip along the foot of the page."""
    draw.rectangle([0, y, W, H], fill=NAVY)
    tf = font(SANS_BOLD, 17)
    draw.text((28, y + 10), "ALSO TODAY", font=tf, fill=(255, 196, 66))
    bf = font(SANS, 15)
    text = ("Macy's Thanksgiving Parade marks 100 years, held Saturday "
            "after its first-ever storm delay  •  5.0 quake off "
            "California felt in Los Angeles  •  Houthi attack on Riyadh "
            "airport kills 12, wounds 300+; Saudi intercepts missiles  •  "
            "Putin meets Trump's envoy in St Petersburg")
    draw_lines(draw, wrap(draw, text, bf, W - 56), 28, y + 36, bf,
               (240, 240, 235), 20)


def build(out_path: Path) -> Path:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    rule(draw, 28, y, W - 28, 2)
    y += 12

    cards = [
        ("STRAIT OF HORMUZ",
         "Two more tankers hit mines near Khasab",
         "Iran's Revolutionary Guard navy says two tankers struck mines "
         "and exploded in flames near Khasab, in the Strait of Hormuz.",
         icon_mine),
        ("KUWAIT",
         "Drone debris kills two Italian technicians",
         "Two Italian Rheinmetall technicians were killed when debris "
         "from an intercepted drone struck them in Kuwait.",
         icon_drone),
        ("GAZA",
         "Funerals held for two aid workers",
         "Two Médecins Sans Frontières guards were buried after an "
         "attack. Seventeen of the group's staff have now died in Gaza.",
         icon_cross),
        ("UKRAINE",
         "Sea-drone strike was not coordinated",
         "Zelenskyy confirmed the 22 November sinking of the frigate "
         "Merkury by sea drones was not cleared with European partners "
         "first.",
         icon_seadrone),
        ("AFGHANISTAN",
         "Blast by a school kills 10, wounds 110",
         "A mining explosives store detonated beside a school in Kunar "
         "province. Most of the casualties are children, officials said.",
         icon_school_burst),
        ("SPAIN",
         "Spain votes in a snap election today",
         "38.7 million voters elect a 350-seat parliament in a snap "
         "general election held today across Spain.",
         icon_ballot),
    ]
    gap = 12
    card_w = (W - 56 - 2 * gap) // 3
    card_h = 186
    for row in range(2):
        for col in range(3):
            kicker, headline, body, icon = cards[row * 3 + col]
            draw_card(img, 28 + col * (card_w + gap), y, card_w, card_h,
                      kicker, headline, body, icon)
        y += card_h + gap

    y = draw_briefs(draw, y + 2)
    draw_also_today(draw, y + 4)

    img.save(out_path, format="PNG")
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Draw the 29 November 2026 front page.")
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT,
                        help="where to write entry.png")
    args = parser.parse_args(argv)
    out = build(args.out)
    size = out.stat().st_size
    print("wrote %s (%d bytes)" % (out, size))
    if size > 1024 * 1024:
        print("error: entry.png is over the 1 MiB limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
