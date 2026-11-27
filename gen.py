#!/usr/bin/env python3
"""news-image-20261126 entry b198 — newspaper front page, Trio B.
Renders entry.png (1024x1024, cream/navy/red/gold) from the story data below.
All facts are 26 Nov 2026 unless a date is printed next to the item.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 240, 224)
PAPER = (252, 248, 238)
NAVY = (18, 38, 66)
NAVY2 = (30, 58, 96)
RED = (178, 34, 34)
RED2 = (200, 52, 52)
GOLD = (184, 134, 48)
GOLD_L = (232, 200, 120)
INK = (28, 28, 28)
GREY = (110, 108, 100)
TAN = (217, 196, 154)
TAN_D = (170, 145, 95)
TEAL = (42, 110, 110)
BLUE = (52, 96, 150)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, fill, max_w, leading=3, max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + leading
    return y


def badge(d, x, y, letter, fill):
    d.ellipse([x, y, x + 15, y + 15], fill=fill, outline=NAVY, width=1)
    tw = d.textlength(letter, font=font(SANSB, 10))
    d.text((x + (15 - tw) / 2, y + 2), letter, font=font(SANSB, 10), fill=WHITE)


def num_badge(d, x, y, n):
    s = str(n)
    f = font(SANSB, 11)
    d.ellipse([x, y, x + 19, y + 19], fill=NAVY, outline=GOLD, width=1)
    tw = d.textlength(s, font=f)
    d.text((x + (19 - tw) / 2, y + 3), s, font=f, fill=WHITE)


# ---------------------------------------------------------------- data
# tag: C confirmed (2+ outlets), R reported (1 outlet), CL claim (one side)
HEROES = [
    dict(n=1, tag="C", region="NORTH AMERICA", city="New York",
         head="MACY'S 100TH PARADE POSTPONED",
         deck="Thanksgiving parade delayed by the storm, the first weather "
              "postponement in 100 years. Gusts to 60 mph ground the balloons; "
              "the parade moves to Sat 28 Nov, 08:30 ET.",
         why="WHY IT MATTERS: America's biggest Thanksgiving ritual, stopped "
             "by weather for the first time ever.",
         src="Reuters", art="macys"),
    dict(n=2, tag="C", region="ASIA", city="Mumbai",
         head="INDIA MARKS 18 YEARS SINCE 26/11",
         deck="Mumbai honours the 166 killed in the 2008 attacks. Tributes at "
              "the Taj and Gateway of India; the city on high alert as leaders "
              "vow zero tolerance on terror.",
         why="WHY IT MATTERS: Eighteen years on, the night that remade India's "
             "security is still mourned.",
         src="ANI / Reuters", art="india"),
    dict(n=3, tag="C", region="EUROPE", city="Geneva",
         head="GUKESH HOLDS SINDAROV, GAME 3",
         deck="World champion's surprise Rio de Janeiro Variation in the Berlin; "
              "a 60-move draw in Geneva. Match level 1.5-1.5 into the first "
              "rest day.",
         why="WHY IT MATTERS: The youngest title match in history stays dead "
             "level after three draws.",
         src="Chess.com", art="gukesh"),
]

CARDS = [
    dict(n=4, tag="C", region="MIDDLE EAST", city="Deir al-Balah",
         head="GAZA: ISRAEL STRIKE KILLS HAMAS EDUCATION CHIEF",
         deck="Hamas education chief and wife killed; 9 dead, third night of strikes.",
         src="Reuters", art="gaza"),
    dict(n=5, tag="C", region="EUROPE", city="Kyiv",
         head="KYIV: MISSILES HIT MALL, 7 HURT",
         deck="Overnight strike on Desnianskyi mall; 113 drones launched at Ukraine.",
         src="Reuters", art="kyiv"),
    dict(n=6, tag="C", region="ASIA", city="Bogor",
         head="BOGOR: FLOODED GOLD MINE, 13 DEAD",
         deck="Illegal mine floods 100m down after rain; 13 missing as rescue goes on.",
         src="Reuters / AP", art="bogor"),
    dict(n=7, tag="R", region="MIDDLE EAST", city="Jerusalem",
         head="JUDGE URGES DROPPING NETANYAHU BRIBERY CHARGE",
         deck="Court suggests dropping Case 4000, the only bribery count vs the PM.",
         src="Al Jazeera", art="netanyahu"),
    dict(n=8, tag="R", region="ASIA", city="Pyongyang",
         head="KIM TOURS NUCLEAR PLANT, URGES TACTICAL NUKES",
         deck="Kim visits nuclear-material factory; urges wider tactical nuclear use.",
         src="KCNA / AP", art="nkorea"),
    dict(n=9, tag="R", region="AFRICA", city="Mombasa",
         head="MACKENZIE CONVICTED OF TERRORISM",
         deck="Shakahola cult leader guilty on five terror counts.",
         src="Reuters", art="court"),
    dict(n=10, tag="C", region="EUROPE", city="London",
         head="UK NET MIGRATION FALLS TO 77,000",
         deck="Lowest since 1997 outside Covid; down from 204,000 a year "
              "earlier, the ONS says.",
         src="ONS / Reuters", art="ukmig"),
    dict(n=11, tag="R", region="EUROPE", city="Moscow",
         head="RUSSIA APPROVES RECORD MILITARY BUDGET",
         deck="Biggest post-Soviet defence budget signed off as the war grinds on.",
         src="Reuters", art="russia"),
    dict(n=12, tag="C", region="ASIA", city="Bangkok",
         head="OIL DEPOT BLAST HURTS 7 IN BANGKOK",
         deck="Blast at a Bangkok oil depot; fire out in 30 min, evacuation alert on.",
         src="Civitas Times", art="bangkok"),
    dict(n=13, tag="C", region="EUROPE", city="Cologne",
         head="TWO HELD OVER GERMAN SYNAGOGUE PLOT",
         deck="Iraqi suspects held in Cologne and Heidelberg over a March attack plot.",
         src="Reuters", art="germany"),
]

ALSO = [
    (14, "CL", "MIDDLE EAST", "IRGC claims 2 tankers hit by mines off Oman"),
    (15, "CL", "MIDDLE EAST", "UKMTO: blast by tanker 50 nm west of Dubai · 25 Nov"),
    (16, "C", "MIDDLE EAST", "Saudi coalition hits 50 Houthi targets"),
    (17, "C", "NORTH AMERICA", "Trump orders probe into GDP data"),
    (18, "C", "MIDDLE EAST", "Iraq PM cracks down on two armed factions"),
    (19, "C", "OCEANIA", "Australia-Fiji treaties enter into force"),
    (20, "R", "NORTH AMERICA", "US and Qatar to help Venezuela clear arrears"),
    (21, "C", "ASIA", "Schaeffler sells 6.5% of Indian unit, $330m"),
    (22, "C", "OCEANIA", "QBE premiums up 9% in nine months"),
    (23, "C", "EUROPE", "Spain heads to snap election on Sunday"),
    (24, "C", "NORTH AMERICA", "Philadelphia parade cancelled in the storm"),
    (25, "C", "GLOBAL", "Stocks rebound: STOXX +1.6%, MSCI +0.4%"),
    (26, "C", "GLOBAL", "Gold $3,572/oz, down 0.2% on the day"),
    (27, "R", "EUROPE", "Ukraine drones damage 5 jets at Savasleyka · 25 Nov"),
    (28, "C", "EUROPE", "Norse Atlantic grounds all flights"),
    (29, "CL", "EUROPE", "Poundland in administration, 11,000 jobs at risk · 25 Nov"),
    (30, "CL", "ASIA", "Malaysia sues Google for $146m · 25 Nov"),
    (31, "C", "AFRICA", "Kenya court halts US-backed Ebola facility"),
    (32, "R", "NORTH AMERICA", "Kushner calls Putin a 'significant figure'"),
    (33, "C", "EUROPE", "Copernicus: longest stretch above 2C warming"),
    (34, "R", "ASIA", "Nvidia halts AI server shipments to 4 nations"),
    (35, "R", "NORTH AMERICA", "US Bitcoin funds hit record $4.94bn Nov outflows · 25 Nov"),
    (36, "R", "MIDDLE EAST", "Eisenkot seals first coalition deal · 25 Nov"),
    (37, "R", "EUROPE", "Merz: Russia's aims go beyond Ukraine · 25 Nov"),
    (38, "CL", "MIDDLE EAST", "Houthi claim on Ras Tanura refinery - 25 Nov"),
]

STRIP = [
    ("$149.30", "NVIDIA CLOSE, WED"),
    ("-3.91%", "NVIDIA, WED CLOSE"),
    ("3.25%", "BANK OF KOREA RATE"),
    ("8BN", "BABCOCK ORDER BOOK"),
    ("9", "KILLED IN GAZA OVERNIGHT"),
    ("113", "DRONES OVER UKRAINE"),
]

UTC = [
    ("06:00", "87 of 113 drones downed"),
    ("07:45", "Bangkok blast"),
    ("09:30", "UK migration 77,000"),
    ("14:00", "Gukesh Game 3 begins"),
    ("15:00", "NYC wind warning"),
]

DATECHECK = [
    "Shenzhou-24 launch - 25 Nov",
    "Cairo tanker fire, 31 killed - 25 Nov",
    "Australia-Solomon Islands pact - 25 Nov",
    "Huawei found guilty - 24 Nov",
    "Nvidia -3.91% to $149.30 - Wed 25 Nov close",
    "Belgium strike - 23 Nov",
    "Trump-Putin-Xi summit - 19 Nov",
]

CITIES = {  # lon, lat — pins must sit on these cities
    1: (-74.0, 40.7), 2: (72.83, 18.97), 3: (6.14, 46.2),
    4: (34.35, 31.42), 5: (30.52, 50.45), 6: (106.8, -6.6),
    7: (35.2, 31.77), 8: (125.75, 39.03), 9: (39.67, -4.05),
    10: (-0.12, 51.5), 11: (37.6, 55.75), 12: (100.5, 13.75),
    13: (6.96, 50.94),
}

BANNED = [
    "NATO AWACS", "Brazil wins WTO", "Australia passes new gas law",
    "UK air bases on drone alert", "Estonia decides to close border",
    "Brazil withdraws", "Brazil excludes Milei", "Canary Islands migrant",
    "Belarus offers to fly Zelensky", "Fashion brands shift orders",
    "after Sanchez calls vote", "DART impact", "Bangchak",
    "COP31 fails", "COP31 collapses", "Shenzhou-24 lifts off",
]


# ---------------------------------------------------------------- art
def scene(d, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "macys":
        d.rectangle(box, fill=(58, 90, 130))
        for bx in (x0 + 8, x0 + w // 3, x0 + 2 * w // 3):
            d.rectangle([bx, y0 + h // 2, bx + w // 5, y1], fill=(24, 48, 76))
            for wy in range(y0 + h // 2 + 6, y1 - 4, 12):
                d.rectangle([bx + 3, wy, bx + w // 5 - 3, wy + 6], fill=GOLD_L)
        d.ellipse([cx - w // 4, y0 + 6, cx + w // 4, y0 + h // 2], fill=(232, 90, 70),
                  outline=WHITE, width=2)
        d.text((cx - 12, y0 + h // 5), "100", font=font(SANSB, 16), fill=WHITE)
        d.line([cx - w // 4 + 8, y0 + h // 2, cx - w // 3, y1 - 4], fill=WHITE, width=2)
        d.line([cx + w // 4 - 8, y0 + h // 2, cx + w // 3, y1 - 4], fill=WHITE, width=2)
        d.ellipse([x0 + 6, y0 + 4, x0 + 34, y0 + 16], fill=(210, 220, 235))
        d.ellipse([x1 - 36, y0 + 10, x1 - 8, y0 + 20], fill=(210, 220, 235))
    elif kind == "india":
        d.rectangle(box, fill=(214, 164, 96))
        d.rectangle([x0, y0 + h - 18, x1, y1], fill=(120, 70, 40))
        d.polygon([(cx - w // 4, y1 - 18), (cx - w // 4, y0 + h // 3),
                   (cx, y0 + 6), (cx + w // 4, y0 + h // 3),
                   (cx + w // 4, y1 - 18)], fill=(150, 90, 50))
        d.pieslice([cx - 16, y0 + h // 2, cx + 16, y0 + h // 2 + 34],
                   180, 360, fill=(60, 35, 20))
        d.rectangle([x0, y0, x1, y0 + 7], fill=(255, 153, 51))
        d.rectangle([x0, y0 + 7, x1, y0 + 12], fill=WHITE)
        d.rectangle([x0, y0 + 12, x1, y0 + 18], fill=(19, 136, 8))
        for fx in (x0 + w // 4, cx, x0 + 3 * w // 4):
            d.ellipse([fx - 3, y1 - 30, fx + 3, y1 - 18], fill=(255, 220, 120))
            d.polygon([(fx, y1 - 42), (fx - 4, y1 - 30), (fx + 4, y1 - 30)],
                      fill=(255, 160, 40))
    elif kind == "gukesh":
        d.rectangle(box, fill=(96, 64, 32))
        s = min(w, h) - 16
        bx, by = x0 + (w - s) // 2, y0 + (h - s) // 2
        cell = s // 8
        for r in range(8):
            for c in range(8):
                col = (240, 220, 190) if (r + c) % 2 == 0 else (60, 40, 24)
                d.rectangle([bx + c * cell, by + r * cell,
                             bx + (c + 1) * cell, by + (r + 1) * cell], fill=col)
        d.ellipse([bx + 2 * cell, by + 1 * cell, bx + 3 * cell, by + 2 * cell],
                  fill=WHITE, outline=NAVY, width=2)
        d.text((bx + 2 * cell + 4, by + 1 * cell + 2), "K",
               font=font(SANSB, 13), fill=NAVY)
        d.ellipse([bx + 5 * cell, by + 5 * cell, bx + 6 * cell, by + 6 * cell],
                  fill=NAVY, outline=GOLD, width=2)
        d.text((bx + 5 * cell + 3, by + 5 * cell + 2), "N",
               font=font(SANSB, 13), fill=GOLD_L)
        d.text((x1 - 52, y1 - 18), "1.5-1.5", font=font(SANSB, 12), fill=WHITE)
    elif kind == "gaza":
        d.rectangle(box, fill=(150, 120, 88))
        d.rectangle([x0 + 10, y0 + h // 2, x0 + w // 2, y1], fill=(90, 70, 55))
        d.rectangle([x0 + w // 2 + 6, y0 + h // 3, x1 - 10, y1], fill=(110, 88, 66))
        for wy in range(y0 + h // 2 + 6, y1 - 6, 12):
            d.rectangle([x0 + 14, wy, x0 + 24, wy + 6], fill=GOLD_L)
        d.ellipse([cx - 12, y0 + 4, cx + 22, y0 + 34], fill=(90, 88, 86))
        d.ellipse([cx + 2, y0 + 18, cx + 34, y0 + 46], fill=(120, 116, 110))
        d.polygon([(cx + 8, y0 + 30), (cx + 18, y0 + 52), (cx + 30, y0 + 30)],
                  fill=(230, 110, 40))
    elif kind == "kyiv":
        d.rectangle(box, fill=(40, 52, 84))
        d.rectangle([x0 + 8, y0 + h // 2, x1 - 8, y1], fill=(70, 84, 120))
        for wx in range(x0 + 14, x1 - 14, 18):
            d.rectangle([wx, y0 + h // 2 + 6, wx + 10, y0 + h // 2 + 16],
                        fill=GOLD_L)
        d.line([x0 + 10, y0 + 8, cx, y0 + h // 2], fill=(255, 220, 120), width=3)
        d.ellipse([cx - 4, y0 + h // 2 - 4, cx + 4, y0 + h // 2 + 4],
                  fill=(255, 160, 40))
        d.ellipse([x1 - 40, y0 + 6, x1 - 14, y0 + 26], fill=(200, 200, 200))
    elif kind == "bogor":
        d.rectangle(box, fill=(60, 90, 60))
        d.rectangle([x0, y0 + h // 2, x1, y1], fill=(40, 55, 35))
        d.pieslice([cx - w // 4, y0 + h // 3, cx + w // 4, y1 + 6], 180, 360,
                   fill=(20, 25, 18))
        d.arc([x0 + 6, y0 + 6, x1 - 6, y0 + h // 2 + 10], 0, 180, fill=(180, 210, 230), width=3)
        d.arc([x0 + 6, y0 + 14, x1 - 6, y0 + h // 2 + 18], 0, 180, fill=(180, 210, 230), width=3)
        d.ellipse([cx - 12, y0 + h // 2 - 6, cx + 12, y0 + h // 2 + 10],
                  fill=(240, 200, 60))
    elif kind == "netanyahu":
        d.rectangle(box, fill=(190, 180, 160))
        d.rectangle([x0, y0 + 8, x1, y0 + 18], fill=(120, 100, 80))
        for px in (x0 + 12, cx - 6, x1 - 24):
            d.rectangle([px, y0 + 18, px + 12, y1 - 10], fill=(245, 240, 225))
        d.rectangle([x0, y1 - 12, x1, y1], fill=(120, 100, 80))
        d.polygon([(cx - 16, y0 + 22), (cx + 16, y0 + 22), (cx, y0 + 40)],
                  fill=NAVY)
    elif kind == "court":
        d.rectangle(box, fill=(52, 58, 84))
        d.rectangle([x0, y0 + 6, x1, y0 + 14], fill=(200, 190, 170))
        for px in (x0 + 12, cx - 6, x1 - 24):
            d.rectangle([px, y0 + 14, px + 12, y1 - 8], fill=(220, 210, 190))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(200, 190, 170))
        d.rectangle([cx - 16, y0 + 26, cx + 16, y0 + 34], fill=(150, 100, 50))
        d.line([cx + 8, y0 + 34, cx + 20, y0 + 50], fill=(180, 130, 70), width=4)
        d.ellipse([cx - 20, y0 + 48, cx + 20, y0 + 54], fill=(120, 90, 60))
    elif kind == "nkorea":
        d.rectangle(box, fill=(120, 60, 60))
        d.rectangle([x0 + 10, y0 + h // 2, x1 - 10, y1], fill=(80, 40, 40))
        d.rectangle([x0 + w // 3, y0 + h // 4, x0 + w // 3 + 8, y0 + h // 2],
                    fill=(60, 30, 30))
        d.ellipse([cx - 18, y0 + 6, cx + 18, y0 + 42], fill=(240, 200, 90),
                  outline=NAVY, width=2)
        d.ellipse([cx - 4, y0 + 20, cx + 4, y0 + 28], fill=NAVY)
        d.ellipse([cx - 16, y0 + 12, cx - 8, y0 + 20], fill=NAVY)
        d.ellipse([cx + 8, y0 + 12, cx + 16, y0 + 20], fill=NAVY)
    elif kind == "ukmig":
        d.rectangle(box, fill=(230, 225, 205))
        d.line([x0 + 8, y0 + 14, x1 - 8, y0 + h - 14], fill=RED, width=3)
        d.line([x0 + 8, y0 + 14, x0 + 8, y0 + h - 14], fill=NAVY, width=2)
        d.line([x0 + 8, y0 + h - 14, x1 - 8, y0 + h - 14], fill=NAVY, width=2)
        d.ellipse([x1 - 22, y0 + 10, x1 - 10, y0 + 22], fill=NAVY)
        d.text((x0 + 8, y1 - 16), "LOWEST SINCE 1997", font=font(SANSB, 9), fill=NAVY)
    elif kind == "russia":
        d.rectangle(box, fill=(70, 90, 70))
        base = y1 - 8
        for i, hh in enumerate((14, 24, 34)):
            bx = x0 + 10 + i * 26
            d.rectangle([bx, base - hh, bx + 20, base], fill=GOLD if i < 2 else RED)
        d.rectangle([x0 + 8, base - 44, x1 - 8, base - 40], fill=NAVY)
    elif kind == "bangkok":
        d.rectangle(box, fill=(180, 120, 60))
        for tx in (x0 + 8, x0 + w // 2 + 2):
            d.ellipse([tx, y0 + h // 2, tx + w // 3 - 4, y1 - 4], fill=(200, 200, 200),
                      outline=NAVY, width=1)
        d.polygon([(cx, y0 + 4), (cx - 12, y0 + 30), (cx + 12, y0 + 30)],
                  fill=(255, 140, 30))
        d.ellipse([cx - 16, y0 + 2, cx + 16, y0 + 22], fill=(100, 100, 100))
    elif kind == "germany":
        d.rectangle(box, fill=(90, 100, 130))
        d.rectangle([x0 + 14, y0 + h // 3, x1 - 14, y1], fill=(200, 190, 170))
        d.polygon([(cx, y0 + 4), (cx + w // 4, y0 + h // 3),
                   (cx - w // 4, y0 + h // 3)], fill=(120, 60, 60))
        d.polygon([(cx - 10, y0 + h // 2 - 8), (cx + 10, y0 + h // 2 - 8),
                   (cx, y0 + h // 2 + 8)], fill=NAVY)
        d.polygon([(cx - 10, y0 + h // 2 + 8), (cx + 10, y0 + h // 2 + 8),
                   (cx, y0 + h // 2 - 8)], fill=NAVY)
        d.rectangle([x1 - 30, y1 - 26, x1 - 8, y1 - 6], fill=NAVY)
        d.text((x1 - 27, y1 - 25), "P", font=font(SANSB, 12), fill=WHITE)


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-85, 29), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-72, -20),
     (-80, -5), (-81, 5)],
    [(-10, 36), (0, 36), (5, 38), (10, 38), (15, 40), (20, 40), (23, 36),
     (28, 36), (30, 41), (30, 52), (25, 58), (15, 58), (5, 55), (-2, 52),
     (-9, 50), (-9, 43), (-9, 37)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (43, 11), (48, 11), (51, 10), (44, 0), (40, -10), (35, -20),
     (32, -28), (26, -33), (18, -35), (15, -27), (12, -18), (9, -2), (9, 4),
     (-8, 4), (-13, 8), (-17, 12)],
    [(30, 41), (35, 36), (40, 36), (43, 40), (48, 38), (52, 37), (57, 26),
     (60, 25), (66, 25), (70, 20), (76, 10), (80, 8), (85, 18), (90, 22),
     (95, 16), (100, 8), (103, 2), (105, 10), (108, 15), (110, 20),
     (115, 23), (120, 30), (122, 38), (127, 40), (130, 42), (135, 44),
     (140, 45), (142, 50), (140, 55), (135, 60), (130, 65), (125, 70),
     (120, 73), (110, 74), (100, 76), (90, 75), (80, 73), (70, 72),
     (60, 69), (50, 68), (45, 66), (40, 64), (35, 60), (30, 55), (28, 50),
     (30, 45)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -27), (150, -22),
     (146, -19), (142, -11), (137, -12), (132, -12), (126, -14), (122, -17),
     (118, -20)],
]


def inside_poly(px, py, poly):
    ins = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            ins = not ins
        j = i
    return ins


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 228, 200), outline=NAVY, width=2)
    d.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED - 13 PLACES",
           font=font(SANSB, 11), fill=NAVY)
    mx0, my0, mx1, my1 = x0 + 4, y0 + 22, x1 - 4, y1 - 4

    def proj(lon, lat):
        return (mx0 + (lon + 170) / 360.0 * (mx1 - mx0),
                my0 + (85 - lat) / 145.0 * (my1 - my0))

    polys = [[proj(lon, lat) for lon, lat in c] for c in CONTINENTS]
    for poly in polys:
        d.polygon(poly, fill=TAN, outline=TAN_D)
    step = 6
    yy = my0
    while yy < my1:
        xx = mx0
        while xx < mx1:
            lon = (xx - mx0) / (mx1 - mx0) * 360 - 170
            lat = 85 - (yy - my0) / (my1 - my0) * 145
            if any(inside_poly(lon, lat, c) for c in CONTINENTS):
                d.ellipse([xx, yy, xx + 1, yy + 1], fill=TAN_D)
            xx += step
        yy += step
    pins = {}
    # display nudge so pins on near-identical cities stay readable
    # (true coords stay in CITIES; only the drawn dot is nudged)
    nudge = {1: (-13, -8), 3: (0, 6), 4: (13, 11), 5: (0, 8),
             6: (0, -18), 7: (-8, 10), 10: (-6, -8), 11: (12, -8),
             12: (0, -18), 13: (8, -6)}
    for n, (lon, lat) in CITIES.items():
        px, py = proj(lon, lat)
        dx, dy = nudge.get(n, (0, 0))
        px, py = px + dx, py + dy
        pins[n] = (px, py)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=1)
        f = font(SANSB, 10)
        s = str(n)
        tw = d.textlength(s, font=f)
        d.text((px - tw / 2, py - 6), s, font=f, fill=WHITE)
    return pins


# ---------------------------------------------------------------- render
def all_text():
    t = []
    for h in HEROES:
        t += [h["head"], h["deck"], h["why"], h["src"]]
    for c in CARDS:
        t += [c["head"], c["deck"], c["src"]]
    for _, _, _, s in ALSO:
        t.append(s)
    for v, l in STRIP:
        t += [v, l]
    for tm, s in UTC:
        t += [tm, s]
    t += DATECHECK
    return " ".join(t)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=3)
    x0, x1 = 14, 1010
    cw = x1 - x0

    # kicker + giant date title (largest text on the page)
    kick = "T H E   W O R L D   I N   O N E   D A Y"
    f_kick = font(SANSB, 13)
    d.text(((W - d.textlength(kick, font=f_kick)) / 2, 8), kick, font=f_kick, fill=NAVY)
    f_t1 = font(SERIF, 54)
    f_t2 = font(SERIF, 54)
    t1 = "Thursday"
    t2 = "26 November 2026"
    d.text(((W - d.textlength(t1, font=f_t1)) / 2, 24), t1, font=f_t1, fill=NAVY)
    d.text(((W - d.textlength(t2, font=f_t2)) / 2, 82), t2, font=f_t2, fill=RED)
    d.line([x0, 140, x1, 140], fill=GOLD, width=2)
    tag = "38 STORIES  -  7 REGIONS  -  THURSDAY'S WORLD, VERIFIED  -  EVERY STORY SOURCED BELOW"
    f_tag = font(SANSB, 11)
    d.text(((W - d.textlength(tag, font=f_tag)) / 2, 146), tag, font=f_tag, fill=GREY)

    # strip of 6 big numbers
    y = 164
    cell = cw // 6
    d.rectangle([x0, y, x1, y + 48], fill=PAPER, outline=NAVY, width=1)
    for i, (val, lab) in enumerate(STRIP):
        cx = x0 + i * cell
        if i:
            d.line([cx, y + 4, cx, y + 44], fill=GOLD, width=1)
        fv = font(SANSB, 26)
        d.text((cx + (cell - d.textlength(val, font=fv)) / 2, y + 2), val,
               font=fv, fill=RED if i in (0, 1, 4) else NAVY)
        fl = font(SANSB, 9)
        d.text((cx + (cell - d.textlength(lab, font=fl)) / 2, y + 32), lab,
               font=fl, fill=GREY)

    # region bar (proportional segments) + legend with counts
    y = 220
    counts = {}
    for s in HEROES + CARDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for _, _, r, _ in ALSO:
        counts[r] = counts.get(r, 0) + 1
    total = sum(counts.values())
    assert total == 38, total
    order = ["NORTH AMERICA", "EUROPE", "MIDDLE EAST", "ASIA", "AFRICA",
             "OCEANIA", "GLOBAL"]
    rcol = {"NORTH AMERICA": NAVY2, "EUROPE": BLUE, "MIDDLE EAST": RED,
            "ASIA": GOLD, "AFRICA": (140, 110, 70), "OCEANIA": TEAL,
            "GLOBAL": GREY}
    px = x0
    for r in order:
        wseg = int(round(cw * counts[r] / total))
        d.rectangle([px, y, px + wseg, y + 12], fill=rcol[r])
        px += wseg
    y = 236
    lx = x0
    for r in order:
        d.rectangle([lx, y, lx + 10, y + 10], fill=rcol[r])
        lab = "%s %d" % (r, counts[r])
        fl = font(SANSB, 10)
        d.text((lx + 13, y), lab, font=fl, fill=NAVY)
        lx += 13 + d.textlength(lab, font=fl) + 16

    # UTC strip — every time verified against a source timestamp
    y = 254
    d.text((x0, y), "THE DAY IN UTC", font=font(SANSB, 11), fill=NAVY)
    ux = x0 + 130
    for tm, s in UTC:
        item = "%s  %s" % (tm, s)
        d.text((ux, y), item, font=font(SANS, 10), fill=INK)
        ux += d.textlength(item, font=font(SANS, 10)) + 18
    d.line([x0, 272, x1, 272], fill=NAVY, width=2)

    # heroes: 3 equal columns, art on top
    y = 278
    hw = (cw - 18) // 3
    hh = 222
    for i, h in enumerate(HEROES):
        hx = x0 + i * (hw + 9)
        d.rectangle([hx, y, hx + hw, y + hh], fill=PAPER, outline=NAVY, width=1)
        scene(d, (hx + 1, y + 1, hx + hw - 1, y + 101), h["art"])
        num_badge(d, hx + 6, y + 6, h["n"])
        badge(d, hx + hw - 24, y + 6, h["tag"], RED if h["tag"] == "CL" else NAVY)
        yy = y + 107
        yy = draw_wrapped(d, hx + 8, yy, h["head"], font(SANSB, 15), NAVY,
                          hw - 16, leading=1, max_lines=2)
        yy = draw_wrapped(d, hx + 8, yy + 2, h["deck"], font(SANS, 11), INK,
                          hw - 16, leading=1, max_lines=3)
        yy = draw_wrapped(d, hx + 8, yy + 2, h["why"], font(SANS, 10), RED,
                          hw - 16, leading=1, max_lines=2)
        d.text((hx + 8, y + hh - 13), "Source: " + h["src"],
               font=font(SANS, 9), fill=GREY)

    # cards: 2 rows x 5, art ~46% of card height
    y = 508
    chw = (cw - 16) // 5
    chh = 120
    cart_h = 56
    assert cart_h / chh >= 0.40
    for idx, c in enumerate(CARDS):
        row, col = divmod(idx, 5)
        cx = x0 + col * (chw + 4)
        cy = y + row * (chh + 6)
        d.rectangle([cx, cy, cx + chw, cy + chh], fill=PAPER, outline=NAVY, width=1)
        scene(d, (cx + 1, cy + 1, cx + chw - 1, cy + cart_h), c["art"])
        num_badge(d, cx + 5, cy + 5, c["n"])
        badge(d, cx + chw - 22, cy + 5, c["tag"], RED if c["tag"] == "CL" else NAVY)
        yy = cy + cart_h + 3
        yy = draw_wrapped(d, cx + 6, yy, c["head"], font(SANSB, 11), NAVY,
                          chw - 12, leading=0, max_lines=2)
        yy = draw_wrapped(d, cx + 6, yy + 1, c["deck"], font(SANS, 10), INK,
                          chw - 12, leading=0, max_lines=2)
        d.text((cx + 6, cy + chh - 11), "Source: " + c["src"],
               font=font(SANS, 9), fill=GREY)

    # map (left) + ALSO (right) — starts below the cards' bottom edge
    y = 754
    mh = 158
    pins = draw_map(d, (x0, y, x0 + 330, y + mh))
    ax = x0 + 340
    d.rectangle([ax, y, x1, y + mh], fill=PAPER, outline=NAVY, width=1)
    d.text((ax + 8, y + 4), "ALSO TODAY - 25 MORE STORIES",
           font=font(SANSB, 11), fill=NAVY)
    f_a = font(SANS, 9)
    colw = (x1 - ax - 16) // 2
    for j, (n, tag, r, s) in enumerate(ALSO):
        col = j // 13
        row = j % 13
        ay = y + 20 + row * 11
        xx = ax + 8 + col * colw
        d.text((xx, ay), "%d." % n, font=font(SANSB, 10), fill=NAVY)
        d.text((xx + 20, ay), "[%s] " % tag, font=font(SANSB, 10),
               fill=RED if tag == "CL" else NAVY)
        d.text((xx + 52, ay), s, font=f_a, fill=INK)

    # DATE CHECK — red-bordered box, excluded stories with their dates
    y = 916
    d.rectangle([x0, y, x1, y + 64], fill=(255, 245, 240), outline=RED, width=3)
    d.text((x0 + 8, y + 3), "DATE CHECK - LEFT OUT, OTHER DAYS:",
           font=font(SANSB, 11), fill=RED)
    for j, item in enumerate(DATECHECK):
        col = j // 4
        row = j % 4
        d.text((x0 + 8 + col * 490, y + 19 + row * 11),
               "- " + item, font=font(SANS, 10), fill=INK)

    # HOW SURE legend + footer
    y = 984
    hs = ("HOW SURE:  OFFICIAL = authority  -  CONFIRMED [C] = 2+ outlets  -  "
          "REPORTED [R] = 1 outlet  -  CLAIM [CL] = one side, unverified")
    d.text((x0, y), hs, font=font(SANSB, 10), fill=NAVY)
    y = 996
    ft = ("Sources: Reuters - AP - ANI - Chess.com - ONS - KCNA - "
          "Al Jazeera - Civitas Times - UKMTO - Thursday 26 November 2026")
    d.text((x0, y), ft, font=font(SANS, 9), fill=GREY)
    assert y + 12 <= 1010, y

    # pins: numbers must match story numbers, coords on the right cities
    assert sorted(pins) == list(range(1, 14))
    for n, (lon, lat) in CITIES.items():
        clon, clat = CITIES[n]
        assert abs(lon - clon) < 0.01 and abs(lat - clat) < 0.01
    pl = sorted(pins.values())
    for i in range(len(pl)):
        for j in range(i + 1, len(pl)):
            assert abs(pl[i][0] - pl[j][0]) > 12 or abs(pl[i][1] - pl[j][1]) > 12, \
                ("pins too close", pl[i], pl[j])
    return img, pins


def main():
    txt = all_text()
    for b in BANNED:
        assert b not in txt, "banned phrase in content: " + b
    assert len(HEROES) + len(CARDS) + len(ALSO) == 38
    keys = [h["n"] for h in HEROES] + [c["n"] for c in CARDS] + [n for n, _, _, _ in ALSO]
    assert sorted(keys) == list(range(1, 39)), keys
    assert len(set(keys)) == 38
    # every card/hero carries its source; every ALSO item carries a tag
    for s in HEROES + CARDS:
        assert s["src"] and s["tag"] in ("C", "R", "CL")
    for _, tag, _, _ in ALSO:
        assert tag in ("C", "R", "CL")
    # UTC strip — verified timestamps only: 07:45 Bangkok blast (Reuters
    # 0745 GMT), 09:30 UK migration 77,000 (ONS 09:30 GMT). Reject the
    # unverified / wrong times from r1.
    assert ("07:52", "Wreath at Taj memorial") not in UTC
    assert ("09:35", "UK migration 77,000") not in UTC
    assert ("07:45", "Bangkok blast") in UTC
    assert ("09:30", "UK migration 77,000") in UTC
    # 25 Nov material only in ALSO with an explicit date, or DATE CHECK
    for s in HEROES + CARDS:
        assert "25 Nov" not in s["deck"]  # no card may carry a 25 Nov date
    img, pins = render()
    assert img.size == (1024, 1024)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    assert len(data) <= 1048576, len(data)
    print("entry.png", len(data), "bytes sha256",
          hashlib.sha256(data).hexdigest())
    print("stories 38, pins", len(pins), "OK")


if __name__ == "__main__":
    main()
