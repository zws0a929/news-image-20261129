#!/usr/bin/env python3
"""Draw the front page of THE WORLD TODAY for Sunday, 29 November 2026.

Renders one fixed 1024x1024 newspaper front page with Pillow and writes
entry.png next to this script. Every string, position and colour is a
literal in this file: there is no randomness, no clock, no network and no
input file, so two runs produce byte-identical output.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
MUTED = (74, 74, 68)
RED = (158, 27, 27)
NAVY = (31, 58, 95)
RULE = (150, 142, 125)
CARD_FILL = (255, 253, 247)
STRIP_FILL = (31, 58, 95)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def pick_font(path, size):
    return ImageFont.truetype(path, size)


def split_lines(draw, text, font, max_width):
    """Greedy word wrap: returns the lines that fit inside max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centred(draw, y, text, font, fill, width=CANVAS_W):
    draw.text(((width - draw.textlength(text, font=font)) / 2, y),
              text, font=font, fill=fill)


def rule(draw, y, x0=40, x1=984, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def tag_chip(draw, x, y, label, font):
    pad_x = 10
    pad_y = 5
    w = int(draw.textlength(label, font=font)) + pad_x * 2
    h = 26
    draw.rectangle([x, y, x + w, y + h], fill=RED)
    draw.text((x + pad_x, y + pad_y), label, font=font, fill=(255, 255, 255))
    return w


def draw_globe(draw, cx, cy, radius, outline):
    """A tiny globe: a circle with two meridian arcs and one parallel."""
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 outline=outline, width=2)
    draw.arc([cx - radius, cy - radius, cx + radius, cy + radius],
             start=270, end=90, fill=outline, width=2)
    draw.ellipse([cx - radius // 2, cy - radius, cx + radius // 2,
                  cy + radius], outline=outline, width=2)
    draw.line([(cx - radius, cy), (cx + radius, cy)], fill=outline, width=2)


def draw_masthead(draw):
    name_font = pick_font(SERIF_BOLD, 68)
    date_font = pick_font(SANS, 22)
    small_font = pick_font(SANS_BOLD, 15)
    draw_globe(draw, 62, 62, 26, NAVY)
    draw_globe(draw, 962, 62, 26, NAVY)
    centred(draw, 28, "THE WORLD TODAY", name_font, INK)
    centred(draw, 108, "Sunday, November 29, 2026", date_font, RED)
    draw.text((40, 138), "ONE IMAGE  •  THE WORLD IN A DAY",
              font=small_font, fill=MUTED)
    draw.text((984 - draw.textlength("PRICE: ONE READ", font=small_font), 138),
              "PRICE: ONE READ", font=small_font, fill=MUTED)
    rule(draw, 160, width=3, fill=INK)


def draw_lead(draw):
    headline_font = pick_font(SERIF_BOLD, 40)
    body_font = pick_font(SANS, 21)
    tag_font = pick_font(SANS_BOLD, 14)
    tag_chip(draw, 40, 178, "TAIWAN  •  ELECTION", tag_font)
    headline = "Taiwan votes: KMT takes 11 of 22 mayoral seats"
    lines = split_lines(draw, headline, headline_font, 944)
    y = 214
    for line in lines:
        draw.text((40, y), line, font=headline_font, fill=INK)
        y += 48
    body = ("The DPP holds 10 seats as voters back the KMT in the local "
            "elections. The nuclear-power referendum passes with 62 "
            "percent: 7.43m in favour, 4.56m against.")
    y += 6
    for line in split_lines(draw, body, body_font, 944):
        draw.text((40, y), line, font=body_font, fill=MUTED)
        y += 29
    rule(draw, 378, width=2)


CARD_STORIES = [
    ("STRAIT OF HORMUZ", "Two more tankers hit mines off Khasab",
     "Iran's Revolutionary Guard navy says two tankers struck mines "
     "near Khasab and caught fire."),
    ("KUWAIT", "Drone debris kills two Italian technicians",
     "Two technicians working for Rheinmetall of Italy are killed by "
     "debris from an intercepted drone."),
    ("GAZA", "Funerals for two MSF guards killed in attack",
     "MSF buries two guards killed in an attack. Seventeen of its staff "
     "have now been killed in Gaza."),
    ("UKRAINE", "Zelenskyy: sea-drone strike was not coordinated",
     "The 22 November attack that sank the frigate Merkury was not "
     "coordinated with Europe, Zelenskyy says."),
    ("AFGHANISTAN", "Blast by a school in Kunar kills 10, injures 110",
     "A mining explosives store explodes beside a school in Kunar. Most "
     "of the injured are children."),
    ("SPAIN", "Spain votes today in a snap general election",
     "Some 38.7 million voters choose 350 seats in the Congress of "
     "Deputies in a snap election today."),
]


def draw_cards(draw):
    title_font = pick_font(SERIF_BOLD, 21)
    body_font = pick_font(SANS, 16)
    tag_font = pick_font(SANS_BOLD, 12)
    x0, y0 = 40, 388
    cw, ch = 462, 132
    gx, gy = 20, 10
    for index, (tag, title, body) in enumerate(CARD_STORIES):
        col = index % 2
        row = index // 2
        x = x0 + col * (cw + gx)
        y = y0 + row * (ch + gy)
        draw.rectangle([x, y, x + cw, y + ch], fill=CARD_FILL,
                       outline=RULE, width=1)
        draw.rectangle([x, y, x + 6, y + ch], fill=NAVY)
        draw.text((x + 20, y + 10), tag, font=tag_font, fill=RED)
        ty = y + 34
        for line in split_lines(draw, title, title_font, cw - 36):
            draw.text((x + 20, ty), line, font=title_font, fill=INK)
            ty += 26
        by = ty + 4
        for line in split_lines(draw, body, body_font, cw - 36)[:2]:
            draw.text((x + 20, by), line, font=body_font, fill=MUTED)
            by += 21


def draw_brief(draw):
    heading_font = pick_font(SERIF_BOLD, 24)
    body_font = pick_font(SANS, 17)
    y = 812
    draw.text((40, y), "IN BRIEF", font=heading_font, fill=INK)
    rule(draw, y + 34, width=2, fill=INK)
    items = [
        "Davis Cup: Spain beat Britain 2-0, with Alcaraz in the side, to reach the final.",
        "US Air Force flagship cloud platform Cloud One is hacked, Reuters reports.",
        "Israel: Netanyahu backs a rotation deal with Gantz (Eisenkot) as PM first; talks stall.",
    ]
    by = y + 46
    for item in items:
        draw.text((40, by), "•", font=body_font, fill=RED)
        for line in split_lines(draw, item, body_font, 900):
            draw.text((64, by), line, font=body_font, fill=INK)
            by += 23
        by += 2


def draw_also_today(draw):
    heading_font = pick_font(SANS_BOLD, 15)
    body_font = pick_font(SANS, 15)
    # The ALSO TODAY strip sits at the foot of the page and holds two
    # wrapped lines so all four remaining stories are readable.
    strip_y = 940
    draw.rectangle([0, strip_y, CANVAS_W, CANVAS_H], fill=STRIP_FILL)
    draw.text((40, strip_y + 8), "ALSO TODAY", font=heading_font,
              fill=(255, 255, 255))
    also = ("Macy's Thanksgiving Parade marks 100 years, a day late after a "
            "storm  •  5.0 quake off California, felt in Los Angeles  •  "
            "Houthi attack on Riyadh airport kills 12, injures 300+  •  "
            "Putin meets Trump's envoy in St. Petersburg")
    by = strip_y + 30
    for line in split_lines(draw, also, body_font, 944):
        draw.text((40, by), line, font=body_font, fill=(255, 255, 255))
        by += 19


def build_page():
    image = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(image)
    draw_masthead(draw)
    draw_lead(draw)
    draw_cards(draw)
    draw_brief(draw)
    draw_also_today(draw)
    return image


def main():
    page = build_page()
    page.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png 1024x1024")


if __name__ == "__main__":
    main()
