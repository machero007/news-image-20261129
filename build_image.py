#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news poster (1024x1024, deterministic).

Run: python3 build_image.py  -> writes entry.png next to this file and
prints its sha256. Two runs must produce identical bytes.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FB = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
FR = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# Palette
PAPER = (247, 243, 234, 255)
INK = (20, 20, 20, 255)
NAVY = (14, 42, 71, 255)
NAVY2 = (24, 64, 105, 255)
RED = (178, 34, 34, 255)
GOLD = (201, 162, 39, 255)
TEAL = (15, 118, 110, 255)
GREY = (90, 90, 90, 255)
CARD = (255, 255, 255, 255)
LINE = (200, 192, 176, 255)
YELLOW = (255, 214, 64, 255)

# ---- story content (all verified 29 Nov 2026, see report) ----
TITLE = "29 NOVEMBER 2026 \u2014 WORLD NEWS IN ONE IMAGE"
SUBTITLE = "SUNDAY  \u2022  THE DAY'S WORLD NEWS, DRAWN AND CHECKED  \u2022  ALL TIMES UTC UNLESS STATED"

PANELS = [
    {
        "kicker": "SPAIN  \u2022  ELECTION",
        "color": RED,
        "headline": "Spain swings right as S\u00e1nchez concedes defeat",
        "sub": "The People\u2019s Party won 134 seats; with far-right Vox on 53 it holds a majority. S\u00e1nchez, PM for eight years, conceded.",
        "motif": "spain",
    },
    {
        "kicker": "UKRAINE  \u2022  WAR",
        "color": NAVY2,
        "headline": "140 drones in one night kill three across Ukraine",
        "sub": "A woman died in Odesa and a mother in Zaporizhzhia; her daughter, 14, survived the rubble. Kyiv says 101 drones were downed.",
        "motif": "ukraine",
    },
    {
        "kicker": "RED SEA  \u2022  ESCALATION",
        "color": TEAL,
        "headline": "Pakistan sends troops to Saudi Arabia as Houthis threaten ports",
        "sub": "Islamabad announced the deployment on Sunday. The Houthis say they hit Jeddah port and gas plants and warned shipping to leave.",
        "motif": "redsea",
    },
    {
        "kicker": "SWITZERLAND  \u2022  REFERENDUM",
        "color": (120, 90, 10, 255),
        "headline": "Swiss vote to ease arms exports, 54.3% to 45.7%",
        "sub": "Sales to 36 Western states will be allowed even when they are at war. Exports to Ukraine stay banned, the government says.",
        "motif": "swiss",
    },
]

MORE = [
    ("ALBANIA:", "Second day of student protests in Tirana; 12 more hurt Sunday as police use tear gas and rubber bullets."),
    ("MYANMAR:", "Strikes reported Sunday killed 49 on Saturday in Rakhine and Kayah, including wedding guests; tolls unverified."),
    ("GAZA:", "UN chief condemns killing of two MSF staff in a Friday-night clinic strike; Israel calls them Hamas operatives."),
    ("AFGHANISTAN:", "Blast near a Kunar school kills 10 and wounds 110, mostly children; officials blame a mining explosives depot."),
    ("EL NI\u00d1O FLOODS:", "Record 143 mm of rain swamps Piura; 34 dead in Ecuador as floods force polling stations to move."),
    ("CRETE:", "About 2,000 migrants reach the island by boat since Friday; Greece calls it the year\u2019s hardest influx."),
    ("TAIWAN:", "KMT holds Taipei with 53.7% of the vote, but the ruling DPP doubles its local wins to 10."),
    ("VICTORIA:", "Labor is routed in the weekend state vote; the Coalition\u2019s Jess Wilson is set to become premier."),
    ("GEORGIA:", "Tens of thousands rallied in Tbilisi on Saturday, two years after EU accession talks were frozen."),
    ("DUTERTE:", "The ex-Philippine leader\u2019s ICC murder trial opens on Monday in The Hague; he faces three counts."),
    ("KAMCHATKA:", "A magnitude 6.7 quake strikes Russia\u2019s far east early on Sunday; deep, with no damage reported."),
    ("LOS ANGELES:", "Aftershocks pass 100 after Saturday\u2019s magnitude 5.0 quake; a 3.6 tremor jolts the city on Sunday."),
    ("HONG KONG:", "A warehouse blaze probe follows Saturday\u2019s fire, which evacuated about 200; city inspects renovation sites."),
    ("MIKE LOVE:", "The Beach Boys co-founder and frontman dies at 85; his death was announced on Saturday night."),
    ("RUGBY:", "France beat South Africa 40-34 at Twickenham to win the first Nations Championship title."),
    ("QATAR GP:", "Champion Kimi Antonelli wins in Qatar; Mercedes take 1-2 as debris ruins team-mate Russell\u2019s race."),
    ("DAVIS CUP:", "Lorenzo Musetti leads Italy to a fourth straight title, beating Spain in the final."),
    ("SPACE:", "China\u2019s Shenzhou-23 undocks from its space station with a Pakistani astronaut aboard, heading home."),
]

WIRE = [
    ("07:30 UTC", "Ukraine says 101 of 140 Russian drones were downed overnight."),
    ("11:00 UTC", "Swiss polls close in the referendum on easing arms exports."),
    ("15:42 UTC", "Shenzhou-23 undocks from China\u2019s space station, Xinhua reports."),
    ("17:36 UTC", "BBC: about 2,000 migrants have reached Crete by boat since Friday."),
]

TICKER = ("SPAIN\u2019S RIGHT WINS \u2022 140 DRONES HIT UKRAINE \u2022 PAKISTAN TROOPS TO SAUDI ARABIA "
           "\u2022 SWISS EASE ARMS EXPORTS \u2022 ANTONELLI WINS QATAR GP \u2022 FRANCE TAKE RUGBY CROWN")


def wrap_words(text, fnt, max_w):
    """Greedy word wrap; asserts no line exceeds max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        assert fnt.getlength(ln) <= max_w + 0.5, "line too wide: %r" % ln
    return lines


def wrap_mixed(lead, rest, fb, fr, max_w):
    """Wrap a bold lead + regular rest; measure each word with its own font.

    Returns list of (segments) where a segment is (text, font).
    """
    words = [(lead, fb)] + [(w, fr) for w in rest.split(" ")]
    lines, cur, cur_w = [], [], 0.0
    for text, fnt in words:
        # split the lead into its words too, keeping bold font
        parts = text.split(" ")
        for i, part in enumerate(parts):
            w = fnt.getlength(part)
            space = fnt.getlength(" ") if cur else 0.0
            if cur and cur_w + space + w > max_w:
                lines.append(cur)
                cur, cur_w = [(part, fnt)], w
            else:
                cur.append((part, fnt))
                cur_w += space + w
    if cur:
        lines.append(cur)
    for ln in lines:
        total = sum(f.getlength(t) for t, f in ln) + sum(
            ln[i][1].getlength(" ") for i in range(len(ln) - 1))
        assert total <= max_w + 0.5, "mixed line too wide: %r" % ([t for t, _ in ln],)
    return lines


def draw_mixed_line(d, x, y, segments):
    cx = x
    for text, fnt in segments:
        d.text((cx, y), text, font=fnt, fill=INK)
        cx += fnt.getlength(text) + fnt.getlength(" ")
    return cx


def motif_spain(d, x, y, w, h):
    # ballot box + three rising bars (all inside the 34px strip)
    d.rectangle([x, y + h - 22, x + 48, y + h - 2], outline=INK, width=2)
    d.rectangle([x + 7, y + h - 28, x + 41, y + h - 22], fill=NAVY)
    d.line([x + 12, y + h - 25, x + 36, y + h - 25], fill=PAPER, width=2)
    bars = [(64, 12, RED), (84, 20, GOLD), (104, 28, TEAL)]
    for bx, bh, col in bars:
        d.rectangle([x + bx, y + h - 2 - bh, x + bx + 15, y + h - 2], fill=col)


def motif_ukraine(d, x, y, w, h):
    # skyline + drone with four rotors
    for bx, bh in [(0, 16), (16, 24), (34, 12), (50, 20)]:
        d.rectangle([x + bx, y + h - 2 - bh, x + bx + 13, y + h - 2], fill=NAVY2)
    cx, cy = x + 110, y + 16
    d.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=INK)
    for dx in (-16, 16):
        d.line([cx + dx - 8, cy - 10, cx + dx + 8, cy - 10], fill=INK, width=2)
        d.line([cx + dx, cy - 5, cx + dx, cy + 2], fill=INK, width=2)
    d.ellipse([cx - 2, cy + 8, cx + 2, cy + 12], fill=RED)


def motif_redsea(d, x, y, w, h):
    # ship hull + waves + dotted missile arc rising to the right
    d.polygon([(x + 6, y + h - 14), (x + 62, y + h - 14), (x + 54, y + h - 2), (x + 14, y + h - 2)], fill=TEAL)
    d.rectangle([x + 24, y + h - 30, x + 44, y + h - 14], fill=TEAL)
    for i in range(6):
        dx = x + 74 + i * 11
        dy = y + 26 - i * 4
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=RED)
    d.ellipse([x + 140 - 3, y + 2 - 3, x + 140 + 3, y + 2 + 3], fill=RED)
    for wy in (y + h - 8, y + h - 2):
        for wx in range(0, 150, 24):
            d.arc([x + wx, wy - 4, x + wx + 16, wy + 4], 180, 360, fill=NAVY2, width=2)


def motif_swiss(d, x, y, w, h):
    # red square with white cross + check ballot (fits the 34px strip)
    d.rectangle([x, y + 2, x + 30, y + 32], fill=RED)
    d.rectangle([x + 13, y + 7, x + 17, y + 27], fill=PAPER)
    d.rectangle([x + 5, y + 15, x + 25, y + 19], fill=PAPER)
    d.rectangle([x + 42, y + 6, x + 78, y + 30], outline=INK, width=2)
    d.line([x + 47, y + 20, x + 55, y + 27, x + 73, y + 11], fill=TEAL, width=3)


MOTIFS = {"spain": motif_spain, "ukraine": motif_ukraine,
          "redsea": motif_redsea, "swiss": motif_swiss}


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_title = font(FB, 29)
    f_sub = font(FR, 14)
    f_kicker = font(FB, 12)
    f_head = font(FB, 20)
    f_body = font(FR, 13)
    f_more_b = font(FB, 13)
    f_more = font(FR, 13)
    f_wire_b = font(FB, 12)
    f_wire = font(FR, 12)
    f_small_b = font(FB, 13)
    f_small = font(FR, 12)

    # ---- header band ----
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.rectangle([0, 88, W, 92], fill=GOLD)
    tw = f_title.getlength(TITLE)
    assert tw <= 1000, "title too wide: %s" % tw
    d.text(((W - tw) / 2, 14), TITLE, font=f_title, fill=(255, 255, 255, 255))
    sw = f_sub.getlength(SUBTITLE)
    assert sw <= 1000, "subtitle too wide"
    d.text(((W - sw) / 2, 56), SUBTITLE, font=f_sub, fill=(210, 220, 235, 255))

    # ---- 2x2 panels ----
    px, py = 16, 104
    pw, ph, gap = 476, 182, 16
    for i, p in enumerate(PANELS):
        x = px + (i % 2) * (pw + gap)
        y = py + (i // 2) * (ph + gap)
        d.rectangle([x, y, x + pw, y + ph], fill=CARD, outline=LINE, width=1)
        d.rectangle([x, y, x + pw, y + 5], fill=p["color"])
        d.text((x + 14, y + 14), p["kicker"], font=f_kicker, fill=p["color"])
        head_lines = wrap_words(p["headline"], f_head, pw - 28)
        assert len(head_lines) <= 2, "headline too long: %r" % (p["headline"],)
        hy = y + 36
        for ln in head_lines:
            d.text((x + 14, hy), ln, font=f_head, fill=INK)
            hy += 25
        sub_lines = wrap_words(p["sub"], f_body, pw - 28)
        assert len(sub_lines) <= 2, "sub too long: %r" % (p["sub"],)
        assert pw - 28 <= 450, "sub width over 450px"
        sy = hy + 4
        for ln in sub_lines:
            d.text((x + 14, sy), ln, font=f_body, fill=INK)
            sy += 19
        # motif strip at the bottom of the panel
        my = y + ph - 40
        d.line([x + 14, my - 4, x + pw - 14, my - 4], fill=LINE, width=1)
        MOTIFS[p["motif"]](d, x + 14, my, pw - 28, 34)

    # ---- UTC wire strip ----
    wy = 104 + 2 * ph + gap + 8  # 492
    wh = 52
    d.rectangle([16, wy, W - 16, wy + wh], fill=NAVY)
    col_w = (W - 32) // 4
    for i, (t, txt) in enumerate(WIRE):
        cx = 16 + i * col_w
        d.text((cx + 10, wy + 6), t, font=f_wire_b, fill=YELLOW)
        lines = wrap_words(txt, f_wire, col_w - 20)
        assert len(lines) <= 2, "wire item too long: %r" % (txt,)
        ly = wy + 24
        for ln in lines:
            d.text((cx + 10, ly), ln, font=f_wire, fill=(255, 255, 255, 255))
            ly += 14

    # ---- More list ----
    my0 = wy + wh + 12
    f_more_h = font(FB, 15)
    d.text((16, my0), "MORE FROM 29 NOVEMBER", font=f_more_h, fill=NAVY)
    d.line([16, my0 + 22, W - 16, my0 + 22], fill=NAVY, width=2)
    col_w = 476
    row_h = 41
    list_y = my0 + 30
    for i, (lead, rest) in enumerate(MORE):
        col = i // 9
        row = i % 9
        x = 16 + col * (col_w + 16)
        y = list_y + row * row_h
        lines = wrap_mixed(lead, rest, f_more_b, f_more, col_w)
        assert len(lines) <= 2, "more item too long: %r" % (lead,)
        ly = y
        for segs in lines:
            draw_mixed_line(d, x, ly, segs)
            ly += 17

    # ---- footer ----
    fy = list_y + 9 * row_h + 6
    d.line([16, fy, W - 16, fy], fill=NAVY, width=2)
    d.text((16, fy + 8), "DATE CHECK: Sunday, 29 November 2026", font=f_small_b, fill=NAVY)
    src = "Sources: Reuters, AP, BBC"
    sw = f_small.getlength(src)
    d.text((W - 16 - sw, fy + 8), src, font=f_small, fill=GREY)
    tick_lines = wrap_words("TICKER: " + TICKER, f_small, W - 32)
    assert len(tick_lines) <= 2, "ticker too long: %d lines" % len(tick_lines)
    ty = fy + 28
    for ln in tick_lines:
        d.text((16, ty), ln, font=f_small, fill=INK)
        ty += 15
    assert ty <= H - 4, "footer overflows canvas: ends at %d" % ty

    assert img.mode == "RGB", "expected RGB image, got %s" % img.mode
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    assert len(data) <= 1048576, "entry.png over 1 MiB: %d" % len(data)
    assert Image.open(OUT).size == (1024, 1024), "wrong size"
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
    print("bytes: %d" % len(data))
    print("size: 1024x1024")


if __name__ == "__main__":
    main()
